# Research Intake Stage-3 Plan (Addendum-Amended) — Dec 8, 2026 Morning Brief (`intake-3682..intake-3756`)

- **Session ID:** `dec08-2026-morning-brief` | **Date:** `2026-12-08` | **Lane HEAD:** `204d5bb540ca46a5484b8304b159790418ef9de5` | **Amended:** `2026-12-08 Addendum (#1 Colab training lifted, #2 PHOTON/Lux non-commercial code reuse, #3 balanced research-depth refinements)`
- **Corpus processed (4 Stage-2 sweeps):** `58` submitted sources (`52` new `intake-3682..intake-3733` + `6` KB re-encounters: `intake-3530`, `intake-3349`, `intake-2652`, `intake-2563`, `intake-3634`, `intake-1113`) + `16` Wave-2 expansions (`intake-3734..intake-3749`) + `7` Wave-3 expansions (`intake-3750..intake-3756`) + Wave-4 Addendum code/Colab re-audits (`w4a`, `w4b`) = **`75` new entries** (`70` `dive-verified`, `1` `dive-overturned`, `4` `stage1-unverified` [3 inline + 1 PDF-only `intake-3743`]).
- **Raw-anchor verification:** `248/248` new claim anchors verified and stamped (`validate_intake.sh --check-anchors` exit `0`).
- **Subagent count by model (Stages 1–2, Waves 1–4):** `5 × opus` (`D01`, `D03`, `D07`, `w2b`, `w4a`), `7 × sonnet` (`D04`, `D06`, `D08`, `D09`, `D11`, `w2c`, `w3a`), `4 × gpt-6.1-sol` (`D02`, `D10`, `w2a`, `w4b`), `4 × gpt-6.1-terra` (`D05`, `D12`, `w2d`, `w3b`), `1 × haiku` (second-reader entailment audit) = **21 workers total**.
- **Stage-3 guardrail:** ZERO unverified metrics from `stage1-unverified` entries (`intake-3731`, `intake-3732`, `intake-3733`, `intake-3743`) are relied upon as proof. ZERO handoffs have been edited (`git status handoffs/` clean).

## Executive Summary & Action Architecture (9 Packets, 24 Boxes, 4 Monitors, 6 Closures)

| Packet | Owner Handoff | Boxes | Core Decision / Deliverable |
|---|---|---|---|
| P1 | `speculative-decoding.md` (`INF-50`) | `QWEN4-MTP-1207-BENCH-1`, `QWEN4-DFLASH-TAP-SOURCE-1`, `QWEN4-FLASHHEAD-OFFLINE-SCREEN-1` | Benchmark `1207` MTP Q8_0 (`26cf4dec…`) alongside pinned pre-1207 `665a2bdf…`; add `mean`/`attn_mix` tap selector in `qwen4exp.cpp`; offline FlashHead containment screen. |
| P2 | `quantization-and-low-bit.md` (`INF-80`) + `kernel-champion-and-promotion.md` (`INF-65`) | `HIP-Q2-0-PLACEMENT-AUDIT-1`, `QWEN4-HC-OVERLAP-AND-ALLOC-GUARD-1`, `KLD-LONG-HORIZON-2K-DRIFT-GATE-1`, `QWEN4-LMHEAD-CS-AND-PLE-PROBE-1` | Confirm whether missing HIP `Q2_0` pushed 6.59 GiB of `GSQ-IQ3_XXS` to CPU (confounding Dec 7 MI210 run); add >2K HC-overlap + all-NaN + `#34030` guards; test 2,048-tok KLD drift; screen Cauchy-Schwarz `lm_head` + PLE placement. |
| P3 | `deepseek-v41-flash-evaluation.md` (`INF-77`) | `C24-CPUSHARE-IDLE-GAP-AND-SYNC-PROBE-1` | Cheap idle-gap + sync-us control on `C24-MOE-CACHE-CPUSHARE-SMOKE` (close uncore/sync hypothesis if `<1.05x` and `<15.5 us/layer`). |
| P4 | `long-context-program.md` (`INF-59`) | `KVQ-SEALKV-BLOCK-MEAN-OFFSET-PROBE-1`, `INF59-AGGREGATION-AND-NONTERM-GATE-1`, `INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1`, `COLAB-PHOTON-KV-COMPRESSOR-27B-1` | SealKV block-mean offset probe; Jet-QSparse aggregation + non-termination gate; **Addendum #2:** Lux@797e992c2 offline KV pooling + PHOTON-Rebuilt recall-only control gating Colab-trained Qwen3.8-27B 16-layer KV compressor (est. 12-32 G4-h). |
| P5 | `speculative-decoding.md` (`INF-50`) | `SPEC-WIDTH-468-AND-DETREND-PROBE-1`, `SPEC-SPLICE-AND-BANDIT-OFFLINE-REPLAY-1` | MI210 width `{4,6,8}` plateau probe around verified `mmvq.cu:727` `4->5` crossover + SPIRIT de-trending for `CAFE-3`; offline Zen 5 replay for Splice + BanditSpec UCB. |
| P6 | `speech-and-multimodal.md` (`INF-79`) + `eval-tower-program.md` (`EVL-14`) | `STT-TSTT-PARAKEET-ZEN5-PARITY-1`, `EVL14-JUDGE-ORDER-SWAP-AUDIT-1` | Zen 5 `tstt`/Parakeet-110M parity vs local `parakeet.cpp` (with TDT duration-0 guards) & MI210 `whisper.cpp`; add randomized order-swap + tie retention to pairwise EVL-14 judges. |
| P7 | `routing-program.md` (`RTG-09`) + `eval-tower-program.md` (`EVL-14`) | `RTG09-RM3-POOL-BEST-AND-SHUFFLE-CONTROL-1`, `EVL14-SKILL-AB-SIMPLE-REWRITE-CONTROL-1` | Offline RouteMatrix best-in-pool + shuffle baselines for RM-3/RC-6a; SkillsBench paired no-skill/original/simple-rewrite baseline contract. |
| P8 | `speculative-decoding.md` (`INF-50`) + `reviewer-control-plane.md` (`REV-02`) | `OP-ABLITERATION-GLP-K1-EXCEPTION-1`, `OP-RESEARCH-INTAKE-DEPTH-REFINEMENTS-1` | Operator rulings on (1) Dec 7 `K1` exception for isolated tool-free GLP hook (`OBLITERATED` swap already declined under K1) and (2) **Addendum #3:** 4 balanced `research-depth` refinements (preserving full Literature Expansion breadth; 'parked tangents' withdrawn). |
| P9 | `speculative-decoding.md` (`INF-50`) | `COLAB-DF2-FT1-REALIGN-PILOT-1`, `COLAB-DF2-BLOCK16-SWEEP-1`, `COLAB-FLASHHEAD-QWEN4-CLUSTER-FIT-1`, `COLAB-DISTILL-DWC-CDOPD-PILOT-1` | **Addendum #1:** Ranked Google AI Ultra 20x Colab training backlog (~200 G4-h/mo + $100/mo Cloud credit; 24h checkpoint/resume; NVIDIA/CUDA only; returns GGUF/safetensors for local MI210/Zen 5 KLD/acceptance/tok-s gates). Own-harness RL stays blocked under K4. |

## Ranked Colab Ultra 20x Training Backlog (~200 G4 GPU-h / ~110 H100 GPU-h Monthly Pool + $100/mo Cloud Credit)

| Rank | Item / Box | Colab Fit | Est. G4 GPU-h (Estimate) | Returning Local Artifact | Local MI210 / Zen 5 Validation Gate |
|---|---|---|---|---|---|
| 1 | `COLAB-DF2-FT1-REALIGN-PILOT-1` (`DF2-FT-1`) | YES | 8–16 h pilot / 21–30 h full + regen | `df2-ft1-*-Q8_0.gguf` | KLD <= 0.005, `:8083` temp-1 acceptance lift vs `0.29–0.39`, paired ABBA tok/s |
| 2 | `COLAB-FLASHHEAD-QWEN4-CLUSTER-FIT-1` | YES (after P1 offline screen) | 2–6 h | `qwen4-mtp-clusters.safetensors` | Zen 5 + MI210 draft acceptance & tok/s vs top-65536 / 248k (verify head exact) |
| 3 | `COLAB-DF2-BLOCK16-SWEEP-1` (`DF2-BLOCK16`) | CONDITIONAL | ~1 h first sweep / 16–32 h full | `df2-block16-Q8_0.gguf` | Local MI210/Zen 5 `dflash.block_size=16` acceptance, KLD, paired ABBA tok/s |
| 4 | `COLAB-PHOTON-KV-COMPRESSOR-27B-1` (P4) | CONDITIONAL (after Lux offline screen) | 12–32 h | `qwen-kv-compressor.safetensors` | Local `Qwen3.8-27B` post-prefill cache rewrite (`379bf8695` bias): KLD, LongBench/RULER, 32K/256K decode tok/s |
| 5 | `COLAB-DISTILL-DWC-CDOPD-PILOT-1` (`DWC` vs `CD-OPD`) | CONDITIONAL | 8–16 h (`DWC`) / 16–32 h (`CD-OPD`) | `student-{dwc,cdopd}-Q8_0.gguf` | Local Zen 5/MI210 KLD, acceptance, held-out benchmark delta (noting CD-OPD 56.8% selector) |
| 6 | `Splice Training` SFT/LoRA (`M4`) | CONDITIONAL (gated on P5 replay) | 4–12 h | `editor-splice-merged-Q8_0.gguf` | Deferred to `M4` until P5 offline replay beats tuned n-gram |
| 7 | `LoopD` / `LoopAhead` drafters (`M1`) | CONDITIONAL (gated on K0 looped model) | 8–24 h | `loop{d,ahead}.safetensors` | Deferred to `M1` until a looped backbone clears local K0 accuracy parity |
| — | `Qwen4 own-harness RL` (`K4`) | **BLOCKED** | (~6.76 h for 120 steps) | None | **BLOCKED** by `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO` (`-8.00 pp`) |

## Per-Claim Second-Reader Entailment Audit (`haiku`, 248 Anchors)
- **Summary:** `total_anchors=248`, `yes=181`, `partial=64`, `no=3`.
- **Disagreements surfaced to operator (none auto-overturned; disputed figures excluded from plan):** `intake-3703 ci1` (NO), `intake-3722 ci1` (NO, misindexed shuffle anchor), `intake-3741 ci3` (NO, Bonsai 1.8–3.9x absent from quote), plus 5 noted `PARTIAL`s (`3744 ci1`, `3726 ci0`, `3734 ci2`, `3714 ci2`, `3710 ci3`).

## Proposed Handoff Boxes & Compiled Brief Specs (Stage 4 applies via `handoff_box.py add --brief`)

### `QWEN4-MTP-1207-BENCH-1` (`P1` -> `handoffs/active/speculative-decoding.md` :: `speculative-decoding-mtp-refresh`)
```markdown
- [ ] **QWEN4-MTP-1207-BENCH-1** [inference] Download ggml-org Qwen4-35B-A3B 1207 MTP Q8_0 (26cf4dec...) alongside the pinned pre-1207 file (665a2bdf..., without overwriting QWEN4-35B-LINEUP-SWAP-PACKAGE-1), measure paired k={1,2,3,4} acceptance and tok/s ABBA on Zen 5 48T and MI210 np={1,4,8}, and reconcile the Zen 5 top-65536 70.13%->66.46% acceptance-log conflict.
      · done when: Paired Zen 5 48T and MI210 np={1,4,8} ABBA receipt JSON filed in epyc-inference-research with SHA-256 of both MTP files, k=1..4 acceptance curves, tok/s CIs, and reconciled top-65536 acceptance verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md`
      · stop rule: Stop-on-answer after 3 interleaved ABBA pairs per arm with CI excluding 1.0x or confirming parity; stop-on-futility if 1207 head fails KLD/identity or shows <+2% mean accepted length at k=3.
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--acceptance`:** `Paired Zen 5 48T + MI210 np={1,4,8} ABBA JSON receipt filed with both MTP SHA-256s and reconciled top-65536 acceptance note.`

### `QWEN4-DFLASH-TAP-SOURCE-1` (`P1` -> `handoffs/active/speculative-decoding.md` :: `dflash2-block-drafter-experimental-build`)
```markdown
- [ ] **QWEN4-DFLASH-TAP-SOURCE-1** [inference] Add a per-draft DFlash2 layer-input tap selector (mean vs attn_mix via GGUF metadata + CLI flag, defaulting to mean so incoai Flash-Next stays byte-identical) in experimental src/models/qwen4exp.cpp, verify single-stream bit-identity, and run a paired mean vs attn_mix acceptance screen before any RadixArk Qwen4 DFlash2 trial.
      · done when: Experimental qwen4exp.cpp supports mean/attn_mix tap selection with 0 greedy diff on mean default and paired mean vs attn_mix acceptance receipt filed on MI210/Zen 5.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d01-llamacpp-aiter-exl3.md research/deep-dives/intake-20261208-dec8/w2a-prs-and-gufo.md research/deep-dives/intake-20261208-dec8/w3a-dflash-gist-and-parakeet.md`
      · stop rule: Stop-on-answer once mean-default bit-identity passes and paired mean vs attn_mix acceptance delta is measured across code and prose prompts; stop-on-futility if tap selector alters mean-default tokens.
```
- **Brief `--where`:** `epyc-llama:src/models/qwen4exp.cpp` | **Brief `--acceptance`:** `Mean-default single-stream bit-identity PASS + paired mean vs attn_mix acceptance receipt filed.`

### `QWEN4-FLASHHEAD-OFFLINE-SCREEN-1` (`P1` -> `handoffs/active/speculative-decoding.md` :: `speculative-decoding-mtp-refresh`)
```markdown
- [ ] **QWEN4-FLASHHEAD-OFFLINE-SCREEN-1** [non-inference] Run an offline draft-head cluster-containment screen on saved Qwen4 draft hidden states comparing FlashHead clustered vocabulary lookup against top-65536 draft vocab on Zen 5 (keeping verify head exact; no MI210 kernel work until containment and gather-cost math pass).
      · done when: Offline JSON receipt compares top-1/top-k token containment and estimated gather bytes for FlashHead clusters vs top-65536 on saved Qwen4 hidden states with GO/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md research/deep-dives/intake-20261208-dec8/w2a-prs-and-gufo.md`
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--acceptance`:** `Offline containment + gather-byte JSON receipt filed with GO/DROP verdict.`

### `HIP-Q2-0-PLACEMENT-AUDIT-1` (`P2` -> `handoffs/active/quantization-and-low-bit.md` :: `iqk-iquant-enablement`)
```markdown
- [ ] **HIP-Q2-0-PLACEMENT-AUDIT-1** [inference] Inspect MI210 load logs on champion (184b8c9 / 4db1a4c) for GSQ-IQ3_XXS to confirm whether its 38 Q2_0 tensors (30 ffn_down_exps, 6.59 GiB) fell back to CPU due to absent HIP Q2_0 support, and if confirmed, mark Dec 7 35.13 vs 67.24 t/s MI210 result confounded and scope a HIP Q2_0 kernel follow-on.
      · done when: MI210 tensor-placement audit JSON records exact device assignment for all 38 Q2_0 tensors in GSQ-IQ3_XXS and states whether Dec 7 MI210 throughput is confounded by CPU fallback.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/w2b-lowbit-and-offload.md`
      · stop rule: Stop-on-answer immediately upon reading device-placement log for one MI210 load of GSQ-IQ3_XXS (no multi-rep bench needed).
```
- **Brief `--where`:** `epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu` | **Brief `--acceptance`:** `Tensor-placement JSON receipt confirms CPU vs GPU placement of all 38 Q2_0 tensors.`

### `QWEN4-HC-OVERLAP-AND-ALLOC-GUARD-1` (`P2` -> `handoffs/active/kernel-champion-and-promotion.md` :: `c22-signed-experimental-checks`)
```markdown
- [ ] **QWEN4-HC-OVERLAP-AND-ALLOC-GUARD-1** [non-inference] Add adversarial regression tests covering (a) ggml-alloc HC row-write overlap across 1965/2048/2222/4096/8192-tok ubatch boundaries (Basalt v0.7.1 failure class), (b) all-NaN row sentinel safety on gfx90a asm top-k (AITER e62e1a7), and (c) an explicit rebase guard requiring PR #34030 view-parent reuse before any upstream PR #33721 sync.
      · done when: Adversarial overlap + all-NaN unit tests pass on experimental branch and rebase-hygiene note pins #34030 as prerequisite to #33721.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d01-llamacpp-aiter-exl3.md research/deep-dives/intake-20261208-dec8/d10-photon-basalt-hc-overlap.md`
```
- **Brief `--where`:** `epyc-llama:ggml/src/ggml-alloc.c, epyc-llama:ggml/src/ggml-cuda/topk-moe-asm-gfx90a.cu` | **Brief `--acceptance`:** `Adversarial HC overlap + all-NaN unit tests PASS; #34030->#33721 guard recorded.`

### `KLD-LONG-HORIZON-2K-DRIFT-GATE-1` (`P2` -> `handoffs/active/kernel-champion-and-promotion.md` :: `c22-signed-experimental-checks`)
```markdown
- [ ] **KLD-LONG-HORIZON-2K-DRIFT-GATE-1** [inference] Measure paired short (24-128 tok) vs long-horizon (2,048+ tok) mean/max KLD on MI210 Qwen4 Q8_0 vs F16/BF16 reference to verify our KLD gate catches late-context quant accumulation drift (alesha-pro@8ae16c8 reported 0.0033->0.217 KL jump at 2,048 tokens).
      · done when: MI210 2,048-tok KLD receipt JSON reports per-horizon (24, 128, 512, 2048 tok) mean/max KLD and recommends whether to raise the minimum KLD gate horizon.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d02-qwen4fast-playbook.md research/deep-dives/intake-20261208-dec8/w2a-prs-and-gufo.md`
      · stop rule: Stop-on-answer once 2,048-tok paired KLD curve is recorded across >=4 prompts; stop-on-futility if max KLD diverges >0.05 before 512 tokens.
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--acceptance`:** `MI210 24/128/512/2048-tok KLD curve JSON receipt filed.`

### `QWEN4-LMHEAD-CS-AND-PLE-PROBE-1` (`P2` -> `handoffs/active/kernel-champion-and-promotion.md` :: `autokernel-champion-aggregate`)
```markdown
- [ ] **QWEN4-LMHEAD-CS-AND-PLE-PROBE-1** [inference] Run a bounded MI210 + Zen 5 feasibility screen of (a) exact Cauchy-Schwarz row-norm top-k pruning over Qwen4 lm_head (bit-exact greedy vs full matmul) and (b) Qwen4 PLE table placement (VRAM vs pinned host RAM zero-copy over PCIe vs NPS4 DRAM).
      · done when: Paired feasibility JSON reports exact greedy agreement (0 diffs), lm_head latency delta, and PLE placement PCIe/DRAM latency on MI210 + Zen 5 with GO/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d02-qwen4fast-playbook.md`
      · stop rule: Stop-on-answer after smoke timing + greedy-identity check across 3 placements; stop-on-futility if Cauchy-Schwarz pruning yields <2% step saving or any greedy mismatch.
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--acceptance`:** `Feasibility JSON with 0-diff greedy check and 3-placement PLE timings filed.`

### `C24-CPUSHARE-IDLE-GAP-AND-SYNC-PROBE-1` (`P3` -> `handoffs/active/deepseek-v41-flash-evaluation.md` :: `Backlog`)
```markdown
- [ ] **C24-CPUSHARE-IDLE-GAP-AND-SYNC-PROBE-1** [inference] Add a CPU idle-gap control and host-device sync-overhead timing break-out to C24-MOE-CACHE-CPUSHARE-SMOKE to test whether GPU-phase idle gaps or sync cost (>15.5 us/layer threshold per KIWI) contribute to the cpu-share slowdown on single-socket EPYC + MI210.
      · done when: Timing receipt JSON reports idle-gap slowdown ratio and per-layer sync microseconds; closes uncore/sync hypothesis if slowdown <1.05x and sync <15.5 us/layer.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d03-reglut-cpu-expert-offload.md research/deep-dives/intake-20261208-dec8/w2b-lowbit-and-offload.md`
      · stop rule: Stop-on-answer after 3 paired idle-gap vs continuous-CPU runs; close immediately as ruled-out if ratio <1.05x.
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--acceptance`:** `Idle-gap ratio + per-layer sync us JSON receipt filed.`

### `KVQ-SEALKV-BLOCK-MEAN-OFFSET-PROBE-1` (`P4` -> `handoffs/active/long-context-program.md` :: `attention-matching-kv-compaction`)
```markdown
- [ ] **KVQ-SEALKV-BLOCK-MEAN-OFFSET-PROBE-1** [non-inference] Run an offline per-channel across-token block-mean offset subtraction probe on saved Qwen4/27B KV activations prior to q4_0/q4_1 quantization (extending closed NEW-15 without adding SealKV's 128 KiB LUT or CPTC decode kernel).
      · done when: Offline quantization-error and attention-logit KLD receipt compares plain q4_0/q4_1 vs block-mean-subtracted q4_0/q4_1 with GO/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d04-sealkv-jetqsparse.md research/deep-dives/intake-20261208-dec8/w2c-kv-and-abliteration.md`
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--acceptance`:** `Offline block-mean offset KLD/error JSON receipt filed with GO/DROP verdict.`

### `INF59-AGGREGATION-AND-NONTERM-GATE-1` (`P4` -> `handoffs/active/long-context-program.md` :: `triattention-kv-selection`)
```markdown
- [ ] **INF59-AGGREGATION-AND-NONTERM-GATE-1** [non-inference] Add a multi-fact aggregation task and unfinished-episode (non-termination) rate metric to the INF-59 / QSA long-context quality gate (per Jet-QSparse failure mode), and pre-register a post-EA-POOL-SCREEN whole-position MEMENTO scorer comparison.
      · done when: Long-context gate spec includes aggregation accuracy + non-termination rate thresholds and unit-tested scorer hook; post-EA-POOL-SCREEN MEMENTO whole-position comparison pre-registered.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d04-sealkv-jetqsparse.md research/deep-dives/intake-20261208-dec8/d09-memento-ark-whitematter.md`
```
- **Brief `--where`:** `epyc-root:handoffs/active/long-context-program.md` | **Brief `--acceptance`:** `Updated gate spec + unit test for aggregation/non-termination metrics and MEMENTO pre-registration committed.`

### `SPEC-WIDTH-468-AND-DETREND-PROBE-1` (`P5` -> `handoffs/active/speculative-decoding.md` :: `speculative-decoding-mtp-refresh`)
```markdown
- [ ] **SPEC-WIDTH-468-AND-DETREND-PROBE-1** [inference] Run a bounded MI210 verify-width {4, 6, 8} plateau probe anchored on the verified mmvq.cu:727 4->5 MMVQ/MMQ crossover, and incorporate SPIRIT-style prefix-length de-trending plus confidence bounds into the CAFE-3 adaptive width controller spec.
      · done when: MI210 width {4,6,8} paired tok/s + acceptance receipt filed and CAFE-3 controller design updated with prefix-length de-trending and confidence-bound switch guard.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d08-looped-lm-speculation.md`
      · stop rule: Stop-on-answer after 3 interleaved pairs across widths {4,6,8} at fixed context; stop-on-futility if width 6 and 8 differ by <1.5%.
```
- **Brief `--where`:** `epyc-llama:ggml/src/ggml-cuda/mmvq.cu` | **Brief `--acceptance`:** `MI210 width {4,6,8} receipt JSON + CAFE-3 de-trending spec update filed.`

### `SPEC-SPLICE-AND-BANDIT-OFFLINE-REPLAY-1` (`P5` -> `handoffs/active/speculative-decoding.md` :: `speculative-decoding-mtp-refresh`)
```markdown
- [ ] **SPEC-SPLICE-AND-BANDIT-OFFLINE-REPLAY-1** [non-inference] Replay retained frontdoor coding and research traces offline on Zen 5 comparing tuned n-gram/suffix drafters against Splice copy spans and a probe-free cost-aware UCB drafter selector (committed tok/s reward per BanditSpec@4e6dd869) before any server-side per-request speculative.type plumbing.
      · done when: Offline replay JSON reports simulated speedup and regret for Splice copy spans and cost-aware UCB vs fixed best arm with GO/DROP gate for server-side per-request drafter switching.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d11-splice-recycling-cdopd-colab.md research/deep-dives/intake-20261208-dec8/w2d-loop-and-drafter-routing.md research/deep-dives/intake-20261208-dec8/w3b-loop-and-banditspec-repos.md`
```
- **Brief `--where`:** `epyc-orchestrator:src/backends/llama_wire/payloads.py` | **Brief `--acceptance`:** `Offline replay JSON receipt with regret/speedup table and GO/DROP verdict filed.`

### `STT-TSTT-PARAKEET-ZEN5-PARITY-1` (`P6` -> `handoffs/active/speech-and-multimodal.md` :: `multimodal-pipeline`)
```markdown
- [ ] **STT-TSTT-PARAKEET-ZEN5-PARITY-1** [non-inference] Evaluate tstt (--quant q8 --fold-ln) with Parakeet-110M on Zen 5 CPU against local parakeet.cpp (verifying both TDT duration-0 loop guards and normalized WER on clean/noisy/long clips) and MI210 whisper.cpp RTF/VRAM offload before considering AVX-512 VNNI kernels or Qwen-Audio-Jev-Tiny VAD.
      · done when: Zen 5 CPU parity JSON compares tstt vs parakeet.cpp vs MI210 whisper.cpp on WER, RTF, duration-0 edge cases, and RAM/VRAM footprint with GO/DROP recommendation.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d05-mflashkv-tstt-qwenaudiojev.md research/deep-dives/intake-20261208-dec8/w2a-prs-and-gufo.md research/deep-dives/intake-20261208-dec8/w3a-dflash-gist-and-parakeet.md`
```
- **Brief `--where`:** `epyc-root:handoffs/active/speech-and-multimodal.md` | **Brief `--acceptance`:** `Zen 5 STT parity JSON receipt with WER/RTF/duration-0 checks filed.`

### `EVL14-JUDGE-ORDER-SWAP-AUDIT-1` (`P6` -> `handoffs/active/eval-tower-program.md` :: `scoring-infra-standardization`)
```markdown
- [ ] **EVL14-JUDGE-ORDER-SWAP-AUDIT-1** [non-inference] Add randomized answer-order A/B swap and tie-retention checks to pairwise LLM/audio judge harnesses under EVL-14 scoring infrastructure (grounded in Qwen-Audio-Jev 15/32 vs 32/32 order-flip evidence).
      · done when: Pairwise judge harness supports randomized order swap with tie retention and position-consistency reporting; unit test verifies order-flip detection.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d05-mflashkv-tstt-qwenaudiojev.md`
```
- **Brief `--where`:** `epyc-orchestrator:scripts/` | **Brief `--acceptance`:** `Order-swap + tie-retention judge helper and unit test PASS.`

### `RTG09-RM3-POOL-BEST-AND-SHUFFLE-CONTROL-1` (`P7` -> `handoffs/active/routing-program.md` :: `routing-intelligence`)
```markdown
- [ ] **RTG09-RM3-POOL-BEST-AND-SHUFFLE-CONTROL-1** [non-inference] Add RouteMatrix's training-selected best-single-model and share-preserving shuffle baselines to offline RM-3 Pareto promotion and RC-6a routing replay tests (zero live stack changes).
      · done when: Offline routing replay suite computes best-single-model and share-preserving shuffle baselines alongside router Pareto frontier; pytest passes.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md`
```
- **Brief `--where`:** `epyc-orchestrator:tests/` | **Brief `--acceptance`:** `Offline replay baselines implemented and targeted pytest PASS.`

### `EVL14-SKILL-AB-SIMPLE-REWRITE-CONTROL-1` (`P7` -> `handoffs/active/eval-tower-program.md` :: `fable5-window2-findings-01-optimizer-integrity`)
```markdown
- [ ] **EVL14-SKILL-AB-SIMPLE-REWRITE-CONTROL-1** [non-inference] Require paired no-skill, original-skill, and simple-rewrite baselines plus held-out item checks and token-cost accounting in any skill-bank optimization benchmark (per SkillsBench 2612.08318v1).
      · done when: Skill-bank benchmark harness contract/validator enforces paired no-skill, original, and simple-rewrite arms with held-out split and token-cost logging; unit test passes.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md`
```
- **Brief `--where`:** `epyc-root:handoffs/active/eval-tower-program.md` | **Brief `--acceptance`:** `Paired baseline contract + unit test PASS.`

### `OP-ABLITERATION-GLP-K1-EXCEPTION-1` (`P8` -> `handoffs/active/speculative-decoding.md` :: `speculative-decoding-mtp-refresh`)
```markdown
- [ ] **OP-ABLITERATION-GLP-K1-EXCEPTION-1** [operator-decision] Operator decides whether to keep Dec 7 K1 exclusion (declining runtime GLP projection with zero compute) or grant a bounded exception for an isolated, tool-free qwen4exp.cpp post-HC GLP projection prototype (alpha=0 bit-exact 0.000000 KLD, alpha=1 benign KLD + MTP k=2/3 delta + Fool's Gold correctness/degeneracy suite; OBLITERATED weight swap already declined).
      · done when: Operator ruling recorded (KEEP-K1-DECLINE vs BOUNDED-GLP-PROTOTYPE-APPROVED with tool/shell isolation boundary).
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d07-abliteration-glp-weightless.md research/deep-dives/intake-20261208-dec8/w2c-kv-and-abliteration.md`
```
- **Brief `--where`:** `epyc-llama:src/models/qwen4exp.cpp` | **Brief `--acceptance`:** `Operator ruling recorded in speculative-decoding.md.`

### `OP-RESEARCH-INTAKE-DEPTH-REFINEMENTS-1` (`P8` -> `handoffs/active/reviewer-control-plane.md` :: `reviewer-escalation-and-human-gate-policy`)
```markdown
- [ ] **OP-RESEARCH-INTAKE-DEPTH-REFINEMENTS-1** [operator-decision] Operator selects which of the 4 balanced research-depth refinements to adopt into .claude/skills/research-intake/SKILL.md while preserving full Literature Expansion breadth and 4-wave auto-expansion: (i) open every Stage-2 dive brief with 3 framing questions (one idea / its edge / single result that would move it); (ii) run an ADDITIONAL deeper pass on the top 1-2 ranked intakes after normal sweeps (never replacing breadth); (iii) continue auto-expanding dive-surfaced sources but rank and label tangents as 'tangent' so they feed the KB without steering the plan; (iv) apply 'would it say more with half the directions?' only to Stage-3 actionables, never to ingestion/expansion. (Withdrawn: non-expanded 'parked tangents' and any depth-first variant replacing breadth.)
      · done when: Operator selection recorded for all 4 balanced refinements and approved edits applied to .claude/skills/research-intake/SKILL.md (or declined).
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md research/deep-dives/intake-20261208-dec8/w2a-prs-and-gufo.md`
```
- **Brief `--where`:** `epyc-root:.claude/skills/research-intake/SKILL.md` | **Brief `--acceptance`:** `Operator ruling recorded for all 4 balanced refinements.`

### `INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1` (`P4` -> `handoffs/active/long-context-program.md` :: `attention-matching-kv-compaction`)
```markdown
- [ ] **INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1** [non-inference] Adapt Lux@797e992c2 (usable personal non-commercial code) KV pooling math on captured Qwen3.8-27B 16 full-attention layer KV activations (CPU-first offline baseline, gated on reading EA-POOL-SCREEN), plus optional PHOTON-Rebuilt@efd1df053 recall-only vs latent+recall shim comparison to separate retrieval copy-back from KV pooling.
      · done when: Offline Zen 5 screen JSON reports Qwen3.8-27B full-attn KV pooling vs window+landmarks quality/KLD and recall-only control with GO/DROP gate for Colab compressor training.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/w4a-photon-lux-rebuilt-code.md`
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--acceptance`:** `Offline Lux KV pooling + recall-only control JSON receipt filed with GO/DROP verdict.`

### `COLAB-PHOTON-KV-COMPRESSOR-27B-1` (`P4` -> `handoffs/active/long-context-program.md` :: `attention-matching-kv-compaction`)
```markdown
- [ ] **COLAB-PHOTON-KV-COMPRESSOR-27B-1** [non-inference] Train a PHOTON-style learned KV compressor (using Lux@797e992c2 trainer math, ~10:1 chunk ratio + local window + landmarks) on Google AI Ultra 20x Colab against frozen Qwen3.8-27B 16 full-attention layers only (estimate: 12-32 G4 GPU-h, 24h checkpoint/resume), returning compact compressor weights (qwen-kv-compressor.safetensors) for local MI210/Zen 5 KLD, LongBench/RULER, and decode tok/s validation via post-prefill cache rewrite (forward-porting per-cell bias from 379bf8695).
      · done when: Colab-trained qwen-kv-compressor.safetensors archived with SHA-256 and local MI210 + Zen 5 validation receipt reports KLD, LongBench/RULER parity vs full KV, and 32K/256K decode tok/s.
      · gate: INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1        · inputs: `research/deep-dives/intake-20261208-dec8/w4a-photon-lux-rebuilt-code.md research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md`
```
- **Brief `--where`:** `epyc-llama:src/llama-memory-hybrid.cpp, epyc-inference-research:scripts/benchmark/` | **Brief `--acceptance`:** `Compressor weights SHA-256 + local MI210/Zen 5 KLD, LongBench/RULER, and decode tok/s receipt filed.`

### `COLAB-DF2-FT1-REALIGN-PILOT-1` (`P9` -> `handoffs/active/speculative-decoding.md` :: `dflash2-block-drafter-experimental-build`)
```markdown
- [ ] **COLAB-DF2-FT1-REALIGN-PILOT-1** [non-inference] Colab Ultra 20x Rank #1: Execute DF2-FT-1 (27B DFlash2 KL re-alignment pilot on served agentic traffic, target frozen; estimate: 8-16 G4 GPU-h pilot / 21-30 GPU-h full + regen, 24h checkpoint/resume), returning df2-ft1-*-Q8_0.gguf drafter weights for local MI210 + Zen 5 validation (KLD <= 0.005, :8083 temp-1 agentic acceptance lift over 0.29-0.39 baseline, paired ABBA decode tok/s).
      · done when: Colab-trained df2-ft1-*-Q8_0.gguf archived with SHA-256 and local MI210 + Zen 5 ABBA receipt confirms acceptance lift and decode tok/s delta with zero KLD regression.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md`
```
- **Brief `--where`:** `epyc-root:handoffs/active/speculative-decoding.md, epyc-inference-research:scripts/benchmark/` | **Brief `--acceptance`:** `df2-ft1 GGUF SHA-256 + local MI210/Zen 5 acceptance/tok-s ABBA receipt filed.`

### `COLAB-DF2-BLOCK16-SWEEP-1` (`P9` -> `handoffs/active/speculative-decoding.md` :: `dflash2-block-drafter-experimental-build`)
```markdown
- [ ] **COLAB-DF2-BLOCK16-SWEEP-1** [non-inference] Colab Ultra 20x Rank #2/#3: Run DF2-BLOCK16 drafter first sweep on Colab Ultra 20x (estimate: ~1 G4 GPU-h initial sweep; 16-32 G4 GPU-h full block-16 run if sweep clears, 24h checkpoint/resume), returning df2-block16-Q8_0.gguf (with explicit dflash.block_size=16) for local MI210 + Zen 5 acceptance, KLD, and paired tok/s validation.
      · done when: Initial ~1 GPU-h Colab sweep receipt filed with GO/DROP; if GO, df2-block16-Q8_0.gguf SHA-256 + local MI210/Zen 5 paired acceptance and tok/s receipt filed.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md`
```
- **Brief `--where`:** `epyc-root:handoffs/active/speculative-decoding.md, epyc-inference-research:scripts/benchmark/` | **Brief `--acceptance`:** `Colab sweep JSON + (if GO) local MI210/Zen 5 block-16 GGUF validation receipt filed.`

### `COLAB-FLASHHEAD-QWEN4-CLUSTER-FIT-1` (`P9` -> `handoffs/active/speculative-decoding.md` :: `speculative-decoding-mtp-refresh`)
```markdown
- [ ] **COLAB-FLASHHEAD-QWEN4-CLUSTER-FIT-1** [non-inference] Colab Ultra 20x Rank #2: Fit FlashHead-style cluster centroids for the Qwen4-35B-A3B MTP / DFlash2 draft head on Colab Ultra 20x (estimate: 2-6 G4 GPU-h, single session), returning qwen4-mtp-clusters.safetensors for local Zen 5 + MI210 draft acceptance and prefill/decode tok/s validation (verify head kept exact).
      · done when: Cluster centroid artifact archived with SHA-256 and local Zen 5 + MI210 paired receipt compares FlashHead clusters vs top-65536 and full 248k draft vocab on acceptance and tok/s.
      · gate: QWEN4-FLASHHEAD-OFFLINE-SCREEN-1        · inputs: `research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md`
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--acceptance`:** `Cluster centroid SHA-256 + local Zen 5/MI210 acceptance and tok/s receipt filed.`

### `COLAB-DISTILL-DWC-CDOPD-PILOT-1` (`P9` -> `handoffs/active/speculative-decoding.md` :: `speculative-decoding-mtp-refresh`)
```markdown
- [ ] **COLAB-DISTILL-DWC-CDOPD-PILOT-1** [non-inference] Colab Ultra 20x Conditional Rank #4/#7: Run a budget-matched Colab distillation pilot comparing DWC restricted-KL (intake-3645, estimate: 8-16 G4 GPU-h) vs CD-OPD causal step selection (intake-3727, estimate: 16-32 G4 GPU-h, noting 56.8% top-1 causal selector precision) on a small drafter/student, returning Q8_0 GGUF artifacts for local Zen 5 + MI210 KLD and acceptance/eval validation after Ranks #1-#3.
      · done when: Paired DWC vs CD-OPD student Q8_0 GGUF artifacts archived with SHA-256 and local Zen 5 + MI210 KLD, acceptance, and benchmark receipt filed.
      · gate: COLAB-DF2-FT1-REALIGN-PILOT-1        · inputs: `research/deep-dives/intake-20261208-dec8/d11-splice-recycling-cdopd-colab.md research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md`
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--acceptance`:** `DWC vs CD-OPD GGUF SHA-256s + local Zen 5/MI210 validation receipt filed.`

## Closures & Monitors (`K1`–`K6`, `M1`–`M4`, Zero Active Checkboxes)

| ID | Owner | Summary | Closure / Trigger |
|---|---|---|---|
| K1 | `handoffs/active/speculative-decoding.md` | Reject defective abliterated weight swap that drops MTP and degrades reasoning quality. | Directly disqualified on verified parameter deficit (no MTP) and equal-budget GPQA drop. — Durable decline record only. |
| K2 | `handoffs/active/quantization-and-low-bit.md` | Avoid porting low-bit/LUT/wave32-only kernels that fail MI210 or Zen 5 roofline economics. | Hardware arithmetic and code verification rule out all five kernel ports on MI210/Zen 5. — Durable decline record only. |
| K3 | `handoffs/active/long-context-program.md` | Record from-scratch pretraining-only KV architectures (Ark, WhiteMatter, SWAT) as knowledge-only reference. | From-scratch pretraining scale exceeds single-GPU monthly Colab pool. — Durable knowledge record only. |
| K4 | `handoffs/active/harness-program.md` | Keep Qwen4 own-harness RL blocked under HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp) and keep local MI210/EPYC training deferred until kernel parity. | Explicitly preserved NO_GO gate per 2026-12-08 Addendum #1. — Reopen own-harness RL only if new controlled evidence reverses the -8.00 pp NO_GO. |
| K5 | `handoffs/active/harness-program.md` | Decline re-opening phase-split temperature sampling without new primary evidence. | Zero new evidence over closed DROP receipts. — Durable decline record only. |
| K6 | `handoffs/active/coordination-and-churn-pipeline.md` | Preserve verified re-encounter notes and architectural design references (Octopus-SI-OS, Self-Govern, Freehand, HarnessMM, Anthropic, Matt Might). | No distinct immediate engineering gap beyond P7/P8. — Durable knowledge record only. |
| M1 | `handoffs/active/speculative-decoding.md` | Monitor looped-LM self-speculation (LoopD, Recurloop, LoopSpec, LoopAhead, FlashLoop) pending a locally viable looped backbone. | Unfired backbone-quality trigger. — Reopen only when a looped model passes K0 accuracy parity on local GPQA/OlympiadBench gates. |
| M2 | `handoffs/active/cpu-decode-roofline-program.md` | Monitor 16-row interleaved Q2_0 microkernel layout on Zen 5 pending 2-bit quality gate clearance. | Unfired quality-gate trigger. — Reopen only after C-L3-Q38FN or Qwen4 2-bit quality gate passes. |
| M3 | `handoffs/active/kv-cache-program.md` | Monitor MFlashKV's two-stage stream-ordered submit/finish transfer pattern for DRAM-tier KV spill behind MI210. | Unfired DRAM-tier bottleneck trigger. — Reopen only when RTG-58 KVU measurements show host-DRAM KV transfer stalling MI210 decode. |
| M4 | `handoffs/active/long-context-program.md` | Monitor PHOTON-style learned KV compression for Qwen4-35B-A3B and Splice Training SFT/LoRA (est. 4-12 G4-h) pending upstream triggers. | Unfired bottleneck / replay triggers per Wave-4 w4a/w4b. — Reopen Qwen4 compressor when KV capacity or indexer scan limits Qwen4; reopen Splice SFT if P5 offline replay shows material lift over tuned n-gram. |

## Complete recommendation mapping
| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| D8-01 | research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md | Download ggml-org Qwen4-35B-A3B 1207 MTP Q8_0 (26cf4dec...) alongside the pinned pre-1207 file (665a2bdf..., without overwriting QWEN4-35B-LINEUP-SWAP-PACKAGE-1), measure paired k={1,2,3,4} acceptance and tok/s ABBA on Zen 5 48T and MI210 np={1,4,8}, and reconcile the Zen 5 top-65536 70.13%->66.46% acceptance-log conflict. | P1 / QWEN4-MTP-1207-BENCH-1 |
| D8-02 | research/deep-dives/intake-20261208-dec8/d01-llamacpp-aiter-exl3.md | Add a per-draft DFlash2 layer-input tap selector (mean vs attn_mix via GGUF metadata + CLI flag, defaulting to mean so incoai Flash-Next stays byte-identical) in experimental src/models/qwen4exp.cpp, verify single-stream bit-identity, and run a paired mean vs attn_mix acceptance screen before any RadixArk Qwen4 DFlash2 trial. | P1 / QWEN4-DFLASH-TAP-SOURCE-1 |
| D8-03 | research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md | Run an offline draft-head cluster-containment screen on saved Qwen4 draft hidden states comparing FlashHead clustered vocabulary lookup against top-65536 draft vocab on Zen 5 (keeping verify head exact; no MI210 kernel work until containment and gather-cost math pass). | P1 / QWEN4-FLASHHEAD-OFFLINE-SCREEN-1 |
| D8-04 | research/deep-dives/intake-20261208-dec8/w2b-lowbit-and-offload.md | Inspect MI210 load logs on champion (184b8c9 / 4db1a4c) for GSQ-IQ3_XXS to confirm whether its 38 Q2_0 tensors (30 ffn_down_exps, 6.59 GiB) fell back to CPU due to absent HIP Q2_0 support, and if confirmed, mark Dec 7 35.13 vs 67.24 t/s MI210 result confounded and scope a HIP Q2_0 kernel follow-on. | P2 / HIP-Q2-0-PLACEMENT-AUDIT-1 |
| D8-05 | research/deep-dives/intake-20261208-dec8/d01-llamacpp-aiter-exl3.md | Add adversarial regression tests covering (a) ggml-alloc HC row-write overlap across 1965/2048/2222/4096/8192-tok ubatch boundaries (Basalt v0.7.1 failure class), (b) all-NaN row sentinel safety on gfx90a asm top-k (AITER e62e1a7), and (c) an explicit rebase guard requiring PR #34030 view-parent reuse before any upstream PR #33721 sync. | P2 / QWEN4-HC-OVERLAP-AND-ALLOC-GUARD-1 |
| D8-06 | research/deep-dives/intake-20261208-dec8/d02-qwen4fast-playbook.md | Measure paired short (24-128 tok) vs long-horizon (2,048+ tok) mean/max KLD on MI210 Qwen4 Q8_0 vs F16/BF16 reference to verify our KLD gate catches late-context quant accumulation drift (alesha-pro@8ae16c8 reported 0.0033->0.217 KL jump at 2,048 tokens). | P2 / KLD-LONG-HORIZON-2K-DRIFT-GATE-1 |
| D8-07 | research/deep-dives/intake-20261208-dec8/d02-qwen4fast-playbook.md | Run a bounded MI210 + Zen 5 feasibility screen of (a) exact Cauchy-Schwarz row-norm top-k pruning over Qwen4 lm_head (bit-exact greedy vs full matmul) and (b) Qwen4 PLE table placement (VRAM vs pinned host RAM zero-copy over PCIe vs NPS4 DRAM). | P2 / QWEN4-LMHEAD-CS-AND-PLE-PROBE-1 |
| D8-08 | research/deep-dives/intake-20261208-dec8/d03-reglut-cpu-expert-offload.md | Add a CPU idle-gap control and host-device sync-overhead timing break-out to C24-MOE-CACHE-CPUSHARE-SMOKE to test whether GPU-phase idle gaps or sync cost (>15.5 us/layer threshold per KIWI) contribute to the cpu-share slowdown on single-socket EPYC + MI210. | P3 / C24-CPUSHARE-IDLE-GAP-AND-SYNC-PROBE-1 |
| D8-09 | research/deep-dives/intake-20261208-dec8/d04-sealkv-jetqsparse.md | Run an offline per-channel across-token block-mean offset subtraction probe on saved Qwen4/27B KV activations prior to q4_0/q4_1 quantization (extending closed NEW-15 without adding SealKV's 128 KiB LUT or CPTC decode kernel). | P4 / KVQ-SEALKV-BLOCK-MEAN-OFFSET-PROBE-1 |
| D8-10 | research/deep-dives/intake-20261208-dec8/d04-sealkv-jetqsparse.md | Add a multi-fact aggregation task and unfinished-episode (non-termination) rate metric to the INF-59 / QSA long-context quality gate (per Jet-QSparse failure mode), and pre-register a post-EA-POOL-SCREEN whole-position MEMENTO scorer comparison. | P4 / INF59-AGGREGATION-AND-NONTERM-GATE-1 |
| D8-11 | research/deep-dives/intake-20261208-dec8/d08-looped-lm-speculation.md | Run a bounded MI210 verify-width {4, 6, 8} plateau probe anchored on the verified mmvq.cu:727 4->5 MMVQ/MMQ crossover, and incorporate SPIRIT-style prefix-length de-trending plus confidence bounds into the CAFE-3 adaptive width controller spec. | P5 / SPEC-WIDTH-468-AND-DETREND-PROBE-1 |
| D8-12 | research/deep-dives/intake-20261208-dec8/d11-splice-recycling-cdopd-colab.md | Replay retained frontdoor coding and research traces offline on Zen 5 comparing tuned n-gram/suffix drafters against Splice copy spans and a probe-free cost-aware UCB drafter selector (committed tok/s reward per BanditSpec@4e6dd869) before any server-side per-request speculative.type plumbing. | P5 / SPEC-SPLICE-AND-BANDIT-OFFLINE-REPLAY-1 |
| D8-13 | research/deep-dives/intake-20261208-dec8/d05-mflashkv-tstt-qwenaudiojev.md | Evaluate tstt (--quant q8 --fold-ln) with Parakeet-110M on Zen 5 CPU against local parakeet.cpp (verifying both TDT duration-0 loop guards and normalized WER on clean/noisy/long clips) and MI210 whisper.cpp RTF/VRAM offload before considering AVX-512 VNNI kernels or Qwen-Audio-Jev-Tiny VAD. | P6 / STT-TSTT-PARAKEET-ZEN5-PARITY-1 |
| D8-14 | research/deep-dives/intake-20261208-dec8/d05-mflashkv-tstt-qwenaudiojev.md | Add randomized answer-order A/B swap and tie-retention checks to pairwise LLM/audio judge harnesses under EVL-14 scoring infrastructure (grounded in Qwen-Audio-Jev 15/32 vs 32/32 order-flip evidence). | P6 / EVL14-JUDGE-ORDER-SWAP-AUDIT-1 |
| D8-15 | research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md | Add RouteMatrix's training-selected best-single-model and share-preserving shuffle baselines to offline RM-3 Pareto promotion and RC-6a routing replay tests (zero live stack changes). | P7 / RTG09-RM3-POOL-BEST-AND-SHUFFLE-CONTROL-1 |
| D8-16 | research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md | Require paired no-skill, original-skill, and simple-rewrite baselines plus held-out item checks and token-cost accounting in any skill-bank optimization benchmark (per SkillsBench 2612.08318v1). | P7 / EVL14-SKILL-AB-SIMPLE-REWRITE-CONTROL-1 |
| D8-17 | research/deep-dives/intake-20261208-dec8/d07-abliteration-glp-weightless.md | Operator decides whether to keep Dec 7 K1 exclusion (declining runtime GLP projection with zero compute) or grant a bounded exception for an isolated, tool-free qwen4exp.cpp post-HC GLP projection prototype (alpha=0 bit-exact 0.000000 KLD, alpha=1 benign KLD + MTP k=2/3 delta + Fool's Gold correctness/degeneracy suite; OBLITERATED weight swap already declined). | P8 / OP-ABLITERATION-GLP-K1-EXCEPTION-1 |
| D8-18 | research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md | Operator selects which of the 4 balanced research-depth refinements to adopt into .claude/skills/research-intake/SKILL.md while preserving full Literature Expansion breadth and 4-wave auto-expansion: (i) open every Stage-2 dive brief with 3 framing questions (one idea / its edge / single result that would move it); (ii) run an ADDITIONAL deeper pass on the top 1-2 ranked intakes after normal sweeps (never replacing breadth); (iii) continue auto-expanding dive-surfaced sources but rank and label tangents as 'tangent' so they feed the KB without steering the plan; (iv) apply 'would it say more with half the directions?' only to Stage-3 actionables, never to ingestion/expansion. (Withdrawn: non-expanded 'parked tangents' and any depth-first variant replacing breadth.) | P8 / OP-RESEARCH-INTAKE-DEPTH-REFINEMENTS-1 |
| D8-19 | research/deep-dives/intake-20261208-dec8/w4a-photon-lux-rebuilt-code.md | Adapt Lux@797e992c2 (usable personal non-commercial code) KV pooling math on captured Qwen3.8-27B 16 full-attention layer KV activations (CPU-first offline baseline, gated on reading EA-POOL-SCREEN), plus optional PHOTON-Rebuilt@efd1df053 recall-only vs latent+recall shim comparison to separate retrieval copy-back from KV pooling. | P4 / INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1 |
| D8-20 | research/deep-dives/intake-20261208-dec8/w4a-photon-lux-rebuilt-code.md | Train a PHOTON-style learned KV compressor (using Lux@797e992c2 trainer math, ~10:1 chunk ratio + local window + landmarks) on Google AI Ultra 20x Colab against frozen Qwen3.8-27B 16 full-attention layers only (estimate: 12-32 G4 GPU-h, 24h checkpoint/resume), returning compact compressor weights (qwen-kv-compressor.safetensors) for local MI210/Zen 5 KLD, LongBench/RULER, and decode tok/s validation via post-prefill cache rewrite (forward-porting per-cell bias from 379bf8695). | P4 / COLAB-PHOTON-KV-COMPRESSOR-27B-1 |
| D8-21 | research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md | Colab Ultra 20x Rank #1: Execute DF2-FT-1 (27B DFlash2 KL re-alignment pilot on served agentic traffic, target frozen; estimate: 8-16 G4 GPU-h pilot / 21-30 GPU-h full + regen, 24h checkpoint/resume), returning df2-ft1-*-Q8_0.gguf drafter weights for local MI210 + Zen 5 validation (KLD <= 0.005, :8083 temp-1 agentic acceptance lift over 0.29-0.39 baseline, paired ABBA decode tok/s). | P9 / COLAB-DF2-FT1-REALIGN-PILOT-1 |
| D8-22 | research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md | Colab Ultra 20x Rank #2/#3: Run DF2-BLOCK16 drafter first sweep on Colab Ultra 20x (estimate: ~1 G4 GPU-h initial sweep; 16-32 G4 GPU-h full block-16 run if sweep clears, 24h checkpoint/resume), returning df2-block16-Q8_0.gguf (with explicit dflash.block_size=16) for local MI210 + Zen 5 acceptance, KLD, and paired tok/s validation. | P9 / COLAB-DF2-BLOCK16-SWEEP-1 |
| D8-23 | research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md | Colab Ultra 20x Rank #2: Fit FlashHead-style cluster centroids for the Qwen4-35B-A3B MTP / DFlash2 draft head on Colab Ultra 20x (estimate: 2-6 G4 GPU-h, single session), returning qwen4-mtp-clusters.safetensors for local Zen 5 + MI210 draft acceptance and prefill/decode tok/s validation (verify head kept exact). | P9 / COLAB-FLASHHEAD-QWEN4-CLUSTER-FIT-1 |
| D8-24 | research/deep-dives/intake-20261208-dec8/d11-splice-recycling-cdopd-colab.md | Colab Ultra 20x Conditional Rank #4/#7: Run a budget-matched Colab distillation pilot comparing DWC restricted-KL (intake-3645, estimate: 8-16 G4 GPU-h) vs CD-OPD causal step selection (intake-3727, estimate: 16-32 G4 GPU-h, noting 56.8% top-1 causal selector precision) on a small drafter/student, returning Q8_0 GGUF artifacts for local Zen 5 + MI210 KLD and acceptance/eval validation after Ranks #1-#3. | P9 / COLAB-DISTILL-DWC-CDOPD-PILOT-1 |
| D8-25 | intake-3700 | Decline OBLITERATED weight swap (missing 858.6M-param MTP block, GPQA 143->135/198, no enable_thinking). | declined: K1 |
| D8-26 | intake-3684,3685,3687,3693,3739,3740,3743 | Decline RegLUT, CodeGEMM, Decode Late, SealKV/CPTC decode kernels, and ExLlamaV3 v1.7.1 wave32-only ports on MI210/Zen 5. | declined: K2 |
| D8-27 | intake-3711..3713,3744 | Close Ark, WhiteMatter, and SWAT as knowledge-only (from-scratch pretraining only; PHOTON/Lux/PHOTON-Rebuilt promoted to P4). | knowledge_only: K3 |
| D8-28 | handoffs/active/harness-program.md | Keep Qwen4 own-harness RL blocked by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp) and keep local MI210/EPYC training deferred until kernel parity. | declined: K4 |
| D8-29 | intake-3732,3634 | Decline SmallTide phase-temperature re-encounter (no new evidence over closed DROP receipts). | declined: K5 |
| D8-30 | intake-3719,3720,3349,2652,2563,1113 | Record Self-Govern jury caution, Octopus-SI-OS borrow-only patterns, and requested re-encounters as knowledge-only. | knowledge_only: K6 |
| D8-31 | intake-3706..3709,3746..3748,3753..3755 | Monitor looped-LM self-speculation (and conditional Colab LoopD/LoopAhead drafters) until a looped checkpoint passes local K0 accuracy parity. | monitor: M1 |
| D8-32 | intake-3741 | Monitor Zen 5 16-row interleaved Q2_0 layout until 2-bit quality gate clears. | monitor: M2 |
| D8-33 | intake-3694 | Monitor MFlashKV stream-ordered submit/finish batching until MI210 DRAM-tier KV spill becomes a measured bottleneck. | monitor: M3 |
| D8-34 | intake-3714,3715,3723,3731 | Monitor Qwen4-35B-A3B KV compressor (sparse attn already caps KV reads) and Colab Splice SFT (gated on P5 offline replay). | monitor: M4 |

## Stage-3 filing payload
```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-3682",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QWEN4-DFLASH-TAP-SOURCE-1 adds per-draft mean/attn_mix tap selector in experimental qwen4exp.cpp."
      ]
    },
    {
      "id": "intake-3683",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / QWEN4-LMHEAD-CS-AND-PLE-PROBE-1 screens exact Cauchy-Schwarz lm_head bound and PLE placement."
      ]
    },
    {
      "id": "intake-3684",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2: RegLUT declined (batched ternary only, 1.00-1.10x x86, no 4-bit gain, no AVX-512)."
      ]
    },
    {
      "id": "intake-3685",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2: RegLUT repo declined (indexed loads, no AVX-512, table sharing disables >64T)."
      ]
    },
    {
      "id": "intake-3686",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / C24-CPUSHARE-IDLE-GAP-AND-SYNC-PROBE-1 adds idle-gap control to C24-MOE-CACHE-CPUSHARE-SMOKE."
      ]
    },
    {
      "id": "intake-3687",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KVQ-SEALKV-BLOCK-MEAN-OFFSET-PROBE-1 screens block-mean offset offline; SealKV 128 KiB LUT decode kernel declined under K2."
      ]
    },
    {
      "id": "intake-3688",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / INF59-AGGREGATION-AND-NONTERM-GATE-1 adds aggregation + non-termination rate to INF-59 gates."
      ]
    },
    {
      "id": "intake-3689",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / INF59-AGGREGATION-AND-NONTERM-GATE-1 companion blog confirming non-termination failure mode."
      ]
    },
    {
      "id": "intake-3690",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / INF59-AGGREGATION-AND-NONTERM-GATE-1 companion repo; no QSA kernel change needed."
      ]
    },
    {
      "id": "intake-3691",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / QWEN4-HC-OVERLAP-AND-ALLOC-GUARD-1 gates any upstream #33721 sync on porting #34030."
      ]
    },
    {
      "id": "intake-3692",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / QWEN4-HC-OVERLAP-AND-ALLOC-GUARD-1 adds all-NaN top-k regression covering v11 asm hazard."
      ]
    },
    {
      "id": "intake-3693",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2: ExLlamaV3 v1.7.1 declined for EXL3-4 (AMD kernels are wave32-only, excluding CDNA gfx90a)."
      ]
    },
    {
      "id": "intake-3694",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3: MFlashKV stream-ordered submit/finish pattern monitored for MI210 DRAM-tier KV spill."
      ]
    },
    {
      "id": "intake-3695",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / STT-TSTT-PARAKEET-ZEN5-PARITY-1 benchmarks tstt q8+fold-ln vs local parakeet.cpp and MI210 whisper.cpp."
      ]
    },
    {
      "id": "intake-3696",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / KLD-LONG-HORIZON-2K-DRIFT-GATE-1 tests 2,048-tok KLD drift from playbook commit 8ae16c8."
      ]
    },
    {
      "id": "intake-3697",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QWEN4-MTP-1207-BENCH-1 benchmarks 1207 MTP head alongside pinned pre-1207 file."
      ]
    },
    {
      "id": "intake-3698",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QWEN4-MTP-1207-BENCH-1 tests k=1..4 acceptance jump reported in Unsloth discussion #66."
      ]
    },
    {
      "id": "intake-3699",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QWEN4-MTP-1207-BENCH-1 pins SHA-256 verification without overwriting lineup-swap file."
      ]
    },
    {
      "id": "intake-3700",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1: OBLITERATED weight swap declined (missing 858.6M-param MTP block, GPQA 143->135/198, no enable_thinking)."
      ]
    },
    {
      "id": "intake-3701",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / OP-ABLITERATION-GLP-K1-EXCEPTION-1 gates optional isolated qwen4exp.cpp GLP hook on operator K1 ruling."
      ]
    },
    {
      "id": "intake-3702",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / OP-ABLITERATION-GLP-K1-EXCEPTION-1 notes weightless@e390a0a0e lacks Qwen4-35B serving hook."
      ]
    },
    {
      "id": "intake-3703",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / OP-ABLITERATION-GLP-K1-EXCEPTION-1 records retracted 9x claim and lack of correctness scoring."
      ]
    },
    {
      "id": "intake-3704",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QWEN4-FLASHHEAD-OFFLINE-SCREEN-1 screens clustered draft head offline on Zen 5."
      ]
    },
    {
      "id": "intake-3705",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QWEN4-FLASHHEAD-OFFLINE-SCREEN-1 reconciles Embedl DFlash2+FlashHead vs top-65536."
      ]
    },
    {
      "id": "intake-3706",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1: LoopD monitored until a local looped model clears K0 accuracy parity."
      ]
    },
    {
      "id": "intake-3707",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1: Recurloop Transformer monitored (requires pretraining; no local looped model passes K0)."
      ]
    },
    {
      "id": "intake-3708",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1: Recurloop repo monitored under M1."
      ]
    },
    {
      "id": "intake-3709",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1: Recurloop-1.3B weights monitored under M1."
      ]
    },
    {
      "id": "intake-3710",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / INF59-AGGREGATION-AND-NONTERM-GATE-1 pre-registers post-EA-POOL-SCREEN whole-position MEMENTO comparison."
      ]
    },
    {
      "id": "intake-3711",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3: Ark Part 1 blog recorded as knowledge-only (pretraining-only; noted 3.35x vs 3.8x blog/paper discrepancy)."
      ]
    },
    {
      "id": "intake-3712",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3: WhiteMatter v2 recorded as knowledge-only (from-scratch pretraining; halves stored KV, not decode read bandwidth)."
      ]
    },
    {
      "id": "intake-3713",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3: WhiteMatter companion repo recorded as knowledge-only."
      ]
    },
    {
      "id": "intake-3714",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / COLAB-PHOTON-KV-COMPRESSOR-27B-1 trains PHOTON-style learned KV compressor on Colab for Qwen3.8-27B 16 full-attn layers (gated on offline Lux pooling screen)."
      ]
    },
    {
      "id": "intake-3715",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1 & COLAB-PHOTON-KV-COMPRESSOR-27B-1 adopt Lux@797e992c2 KV pooling math and trainer under personal non-commercial use."
      ]
    },
    {
      "id": "intake-3716",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1 includes optional PHOTON-Rebuilt@efd1df053 recall-only vs latent+recall shim control under personal non-commercial use."
      ]
    },
    {
      "id": "intake-3717",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / QWEN4-HC-OVERLAP-AND-ALLOC-GUARD-1 adds >2K ubatch HC row-write overlap regression per Basalt v0.7.1."
      ]
    },
    {
      "id": "intake-3718",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/reviewer-control-plane.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / OP-RESEARCH-INTAKE-DEPTH-REFINEMENTS-1 presents 6 research-depth refinements for operator selection."
      ]
    },
    {
      "id": "intake-3719",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K6: Matt Might research-depth essay recorded as methodological reference."
      ]
    },
    {
      "id": "intake-3720",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K6: DeepMind Self-Govern recorded as reference for REV-02/RTG-34 (human-set rules; no automated expulsion)."
      ]
    },
    {
      "id": "intake-3721",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / EVL14-SKILL-AB-SIMPLE-REWRITE-CONTROL-1 requires paired no-skill/original/simple-rewrite baselines."
      ]
    },
    {
      "id": "intake-3722",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / RTG09-RM3-POOL-BEST-AND-SHUFFLE-CONTROL-1 adds best-in-pool + share-preserving shuffle baselines to RM-3/RC-6a."
      ]
    },
    {
      "id": "intake-3723",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / SPEC-SPLICE-AND-BANDIT-OFFLINE-REPLAY-1 replays Splice copy spans vs tuned n-gram offline on Zen 5."
      ]
    },
    {
      "id": "intake-3724",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / SPEC-SPLICE-AND-BANDIT-OFFLINE-REPLAY-1 tests drafter routing offline before server-side switching."
      ]
    },
    {
      "id": "intake-3725",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / SPEC-WIDTH-468-AND-DETREND-PROBE-1 probes MI210 widths {4,6,8} around verified mmvq.cu:727 4->5 crossover."
      ]
    },
    {
      "id": "intake-3726",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / SPEC-WIDTH-468-AND-DETREND-PROBE-1 borrows SPIRIT prefix-length de-trending + confidence bounds for CAFE-3."
      ]
    },
    {
      "id": "intake-3727",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 / COLAB-DISTILL-DWC-CDOPD-PILOT-1 evaluates CD-OPD vs DWC in conditional Colab distillation pilot after lifting Colab training deferral."
      ]
    },
    {
      "id": "intake-3728",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 seeds ranked Google AI Ultra 20x Colab training backlog (~200 G4-h/mo + $100/mo Cloud credit) across DF2-FT-1, DF2-BLOCK16, FlashHead, PHOTON 27B KV, and conditional DWC/CD-OPD."
      ]
    },
    {
      "id": "intake-3729",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 adopts third-party Colab burn-rate envelope (~180-220 G4-h or ~110 H100-h/mo, 24h checkpoint/resume) as Month-1 ceiling."
      ]
    },
    {
      "id": "intake-3730",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / EVL14-JUDGE-ORDER-SWAP-AUDIT-1 adds order-swap + tie-retention guard; Jev-Tiny VAD deferred until STT parity completes."
      ]
    },
    {
      "id": "intake-3731",
      "integration_disposition": "awaiting_dive",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Inline @orenoa7 (stage1-unverified, no published code/data); unverified numbers excluded, while verified Lux/PHOTON compressor path runs under P4."
      ]
    },
    {
      "id": "intake-3732",
      "integration_disposition": "awaiting_dive",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5: Inline @raspy135 phase-temperature article (stage1-unverified, body unread); declined without new evidence over closed DROP."
      ]
    },
    {
      "id": "intake-3733",
      "integration_disposition": "awaiting_dive",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K6/P8: Inline @Vtrivedy10 explainability-in-hot-path opinion (stage1-unverified); hot-path dive explanation included in P8 proposal #6."
      ]
    },
    {
      "id": "intake-3734",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QWEN4-DFLASH-TAP-SOURCE-1 reconciles PR #33695 and #33879 tap semantics."
      ]
    },
    {
      "id": "intake-3735",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / KLD-LONG-HORIZON-2K-DRIFT-GATE-1 grounds long-horizon Q8 KLD protocol from Maya PR #1579."
      ]
    },
    {
      "id": "intake-3736",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2/P1 provenance check: gufo repo contains no public ROCm FlashHead kernel; offline screen runs first under P1."
      ]
    },
    {
      "id": "intake-3737",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / STT-TSTT-PARAKEET-ZEN5-PARITY-1 pins Parakeet-110M checkpoint provenance/license."
      ]
    },
    {
      "id": "intake-3738",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/reviewer-control-plane.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / OP-RESEARCH-INTAKE-DEPTH-REFINEMENTS-1 anchors actual research-depth SKILL.md body."
      ]
    },
    {
      "id": "intake-3739",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2: CodeGEMM declined (IQ2 sign bits widen codes to 15-18 bits/8 weights, overflowing MI210 64 KB LDS)."
      ]
    },
    {
      "id": "intake-3740",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2: Decode Late declined (hardware proposal; vpdpbusd/sdot4 already fuse mul+add)."
      ]
    },
    {
      "id": "intake-3741",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / HIP-Q2-0-PLACEMENT-AUDIT-1 surfaced missing HIP Q2_0 coverage; Zen 5 16-row Q2_0 layout monitored under M2."
      ]
    },
    {
      "id": "intake-3742",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / C24-CPUSHARE-IDLE-GAP-AND-SYNC-PROBE-1 measures per-layer sync cost against 15.5 us KIWI threshold."
      ]
    },
    {
      "id": "intake-3743",
      "integration_disposition": "awaiting_dive",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2: CPTC PDF-only (stage1-unverified); hand-read confirms 64B table but ALU-bound 0.62x INT4 on GPU; declined for MI210."
      ]
    },
    {
      "id": "intake-3744",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3: SWAT declined (requires from-scratch training and sigmoid attention)."
      ]
    },
    {
      "id": "intake-3745",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / OP-ABLITERATION-GLP-K1-EXCEPTION-1 mandates Fool's Gold correctness+degeneracy scoring if GLP exception approved."
      ]
    },
    {
      "id": "intake-3746",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1: LoopSpec monitored under M1."
      ]
    },
    {
      "id": "intake-3747",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1: LoopAhead monitored under M1."
      ]
    },
    {
      "id": "intake-3748",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1: FlashLoop monitored under M1."
      ]
    },
    {
      "id": "intake-3749",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / SPEC-SPLICE-AND-BANDIT-OFFLINE-REPLAY-1 evaluates probe-free BanditSpec UCB offline."
      ]
    },
    {
      "id": "intake-3750",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QWEN4-DFLASH-TAP-SOURCE-1 uses gist paired mean/attn_mix protocol."
      ]
    },
    {
      "id": "intake-3751",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / STT-TSTT-PARAKEET-ZEN5-PARITY-1 confirms local parakeet.cpp 8x FastConformer subsampling baseline."
      ]
    },
    {
      "id": "intake-3752",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / STT-TSTT-PARAKEET-ZEN5-PARITY-1 adds TDT duration-0 loop-guard parity check."
      ]
    },
    {
      "id": "intake-3753",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1: LoopSpec repo monitored under M1."
      ]
    },
    {
      "id": "intake-3754",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1: LoopAhead repo monitored under M1."
      ]
    },
    {
      "id": "intake-3755",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1: FlashLoop repo monitored under M1."
      ]
    },
    {
      "id": "intake-3756",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / SPEC-SPLICE-AND-BANDIT-OFFLINE-REPLAY-1 adopts BanditSpec@4e6dd869 wall-clock committed-tok/s reward."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Upgrade Qwen4-35B-A3B speculative decoding on Zen 5 and MI210 with the 1207 MTP head, per-draft DFlash2 feature-tap support, and an offline FlashHead containment screen.",
      "implementation_ref": "llama.cpp @ 184b8c9 / 32a68f0 (qwen4exp.cpp:465,362 hard-codes mean); local MTP Q8_0 665a2bdf... is pre-1207; handoffs/active/speculative-decoding.md (INF-50).",
      "gap": "Local MTP Q8_0 misses the 1207 depth-3/4 acceptance jump; local qwen4exp.cpp cannot select attn_mix for RadixArk DFlash2 drafts; Zen 5 top-65536 log has an unreconciled 70.13%->66.46% conflict.",
      "operational_change": "Benchmark ggml-org 1207 MTP head alongside pinned pre-1207 file, add mean/attn_mix tap selector in experimental qwen4exp.cpp, and run offline FlashHead cluster-containment screen on saved hidden states.",
      "benefit_direction": "Higher k=2/3/4 MTP acceptance on CPU 48T and MI210 np4/np8, correct RadixArk DFlash2 feature tap (+31.7% code rate in gist), and calibrated draft-vocab narrowing without risking pinned swap hashes.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Non-destructive alongside download; experimental branch for tap selector; S1 MI210 + S2 Zen 5 bounded ABBA.",
      "closure_basis": "Immediate high-ROI speculative decoding improvements retained under P1."
    },
    "P2": {
      "project_objective": "Verify MI210 Q2_0 GPU coverage (GSQ-IQ3_XXS confound), harden Qwen4 HC/allocator/NaN guards, and test 2K-horizon KLD drift + Cauchy-Schwarz lm_head / PLE placement.",
      "implementation_ref": "llama.cpp @ 184b8c9 / 4db1a4c (no HIP Q2_0 kernel; v11 topk-moe-asm-gfx90a.cu:303 repeats IDs on all-NaN); handoffs/active/kernel-champion-and-promotion.md (INF-65) & quantization-and-low-bit.md (INF-80).",
      "gap": "GSQ-IQ3_XXS has 38 Q2_0 tensors (6.59 GiB ffn_down_exps) that likely fell back to CPU on MI210; no adversarial >2K HC overlap or 2,048-tok KLD drift gate exists; #34030 view-parent reuse absent.",
      "operational_change": "Audit GSQ-IQ3_XXS MI210 placement logs, add HC-overlap/all-NaN tests + #34030 rebase guard, run 2,048-tok KLD drift curve, and screen Cauchy-Schwarz lm_head + PLE placement.",
      "benefit_direction": "Unconfounds MI210 IQ3_XXS evaluation, prevents >2K prompt-tail corruption and NaN expert faults, strengthens KLD gates, and tests exact lm_head/PLE wins.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Load-log placement audit first; experimental branch for regression tests; bounded MI210/Zen 5 feasibility screens.",
      "closure_basis": "Immediate kernel correctness, placement audit, and bounded feasibility screens retained under P2."
    },
    "P3": {
      "project_objective": "Test whether GPU-phase idle gaps or host-device sync latency contribute to the C24-MOE-CACHE-CPUSHARE-SMOKE slowdown on single-socket EPYC + MI210.",
      "implementation_ref": "handoffs/active/deepseek-v41-flash-evaluation.md (INF-77); llama.cpp v11 repack.cpp:4452 already has finer batch-1 split; single-socket EPYC 9655.",
      "gap": "Intel offload's 30-40% uncore slowdown was dual-socket only and KIWI's 1.92 us sync cannot explain 84 ms/tok collapse, but no idle-gap control or per-layer sync timing has been recorded locally.",
      "operational_change": "Add a lightweight idle-gap control and sync-microsecond break-out to C24-MOE-CACHE-CPUSHARE-SMOKE.",
      "benefit_direction": "Fast falsification (<1.05x idle-gap and <15.5 us/layer sync cleanly rules out both causes without BIOS or kernel churn).",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Timing-only control on S1+S2; respects CURRENT-CAMPAIGN.md ban on FCLK BIOS edits.",
      "closure_basis": "Single cheap deciding probe retained under P3."
    },
    "P4": {
      "project_objective": "Upgrade INF-59 long-context quality gates, screen SealKV block-mean offset offline, and execute the non-commercial Lux/PHOTON-Rebuilt + Colab learned KV compressor pipeline on Qwen3.8-27B.",
      "implementation_ref": "Lux@797e992c2, PHOTON-Rebuilt@efd1df053 (fully usable personal non-commercial code); local llama.cpp 379bf8695 per-cell bias; handoffs/active/long-context-program.md (INF-59).",
      "gap": "Current long-context gates lack Jet-QSparse aggregation/non-termination checks; Lux's KV pooling math has not been tested offline on captured Qwen3.8-27B full-attn KV; Colab training deferral is now lifted for frozen-Qwen compressor training.",
      "operational_change": "Run offline block-mean offset & Lux KV pooling + recall-only screens on Zen 5, add aggregation/non-termination gates, and gate Colab Qwen3.8-27B 16-layer KV compressor training (est. 12-32 G4-h) on the offline pooling screen.",
      "benefit_direction": "Tests zero-LUT KV accuracy levers, separates Lux retrieval copy-back from true KV compression, and unlocks derived up to 1.41x 256K decode gain on 27B f16 KV without wasting Colab hours if offline pooling fails.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Zero-GPU offline screens first; Colab CUDA training (24h checkpoint/resume) gated on offline screen; local MI210 + Zen 5 validation via post-prefill cache rewrite.",
      "closure_basis": "Amended per 2026-12-08 Addendum (#1 + #2) and Wave-4 w4a code audit; all license-based closures removed."
    },
    "P5": {
      "project_objective": "Calibrate MI210 speculative verify width around the verified 4->5 MMVQ/MMQ crossover, harden CAFE-3 with SPIRIT de-trending, and replay Splice/BanditSpec offline on Zen 5.",
      "implementation_ref": "llama.cpp mmvq.cu:727 @ 32a68f07a (4->5 dense crossover); epyc-orchestrator@ab2f9aa3 (no live per-round drafter-type switching); handoffs/active/speculative-decoding.md (INF-50).",
      "gap": "Verify widths {4,6,8} have not been plateau-tested against the actual 4->5 crossover; CAFE-3 lacks prefix-length de-trending; Splice/BanditSpec value on local agentic traces is unmeasured.",
      "operational_change": "Run bounded MI210 width {4,6,8} probe, update CAFE-3 spec with SPIRIT de-trending/confidence bounds, and run offline Zen 5 trace replay for Splice copy spans + cost-aware UCB.",
      "benefit_direction": "Optimizes MI210 verify width without wasted compute and validates whether server-side per-request drafter switching is worth building.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "MI210 bounded 3-pair probe + zero-inference offline Zen 5 replay.",
      "closure_basis": "Bounded probe and offline replay gate retained under P5."
    },
    "P6": {
      "project_objective": "Benchmark tstt/Parakeet-110M on Zen 5 CPU for voice-lane MI210 offload and harden pairwise EVL-14 judges against answer-order position bias.",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md (INF-79, local parakeet.cpp has 8x subsampling + duration-0 guards); handoffs/active/eval-tower-program.md (EVL-14).",
      "gap": "tstt CPU WER/RTF and TDT duration-0 guard parity vs local parakeet.cpp and MI210 whisper.cpp are unmeasured; pairwise EVL-14 judges lack mandatory randomized order-swap + tie retention.",
      "operational_change": "Run Zen 5 CPU parity check (tstt vs parakeet.cpp vs MI210 whisper.cpp) and add randomized order-swap + tie-retention checks to EVL-14 pairwise judge helpers.",
      "benefit_direction": "Potential MI210 VRAM offload for voice STT on a few Zen 5 cores and elimination of 15/32-style judge order bias.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Offline Zen 5 CPU benchmark + unit-tested judge helper; no live stack change.",
      "closure_basis": "Immediate CPU parity screen and judge-bias guard retained under P6."
    },
    "P7": {
      "project_objective": "Prevent illusory routing and skill-optimization wins by adding RouteMatrix best-in-pool/shuffle controls to RTG-09 replays and SkillsBench simple-rewrite controls to EVL-14.",
      "implementation_ref": "handoffs/active/routing-program.md (RTG-09 RM-3 / RC-6a); handoffs/active/eval-tower-program.md (EVL-14).",
      "gap": "Offline routing replays do not enforce training-selected best-single-model + share-preserving shuffle baselines; skill benchmarks do not mandate a simple-rewrite baseline alongside no-skill/original.",
      "operational_change": "Add both baseline controls to offline replay/benchmark suites with unit tests (zero live stack changes).",
      "benefit_direction": "Prevents promoting routers or agentic skill optimizers that fail to beat trivial baselines.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Zero-inference offline replay/test updates on S3.",
      "closure_basis": "Immediate offline evaluation-rigor upgrades retained under P7."
    },
    "P8": {
      "project_objective": "Obtain explicit operator rulings on (1) Dec 7 K1 exception for an isolated tool-free GLP projection prototype and (2) the 4 balanced research-depth refinements to /research-intake.",
      "implementation_ref": "src/models/qwen4exp.cpp:412 (v11) / :517 (Wave 36); .claude/skills/research-intake/SKILL.md; handoffs/active/speculative-decoding.md & reviewer-control-plane.md.",
      "gap": "Dec 7 K1 excludes refusal-ablated packs; SKILL.md edits require operator selection across the 4 balanced refinements (preserving full Literature Expansion breadth and 4-wave auto-expansion).",
      "operational_change": "File two explicit [operator-decision] boxes; take zero implementation action on GLP or SKILL.md until operator rules.",
      "benefit_direction": "Preserves safety/provenance boundaries and keeps /research-intake breadth + depth balanced.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Operator decision only; zero compute or skill mutation prior to approval.",
      "closure_basis": "Amended per 2026-12-08 Addendum (#3); non-expanded 'parked tangents' and breadth-reducing variants explicitly withdrawn."
    },
    "K1": {
      "project_objective": "Reject defective abliterated weight swap that drops MTP and degrades reasoning quality.",
      "implementation_ref": "intake-3700 (OBLITERATED); OP-D1 (A) ruling; handoffs/active/speculative-decoding.md.",
      "gap": "OBLITERATED is 858,624,768 parameters short of stock (missing MTP block), drops GPQA 143->135/198 at equal budget, and lacks enable_thinking.",
      "operational_change": "Explicit decline / knowledge-only closure; no download or swap.",
      "benefit_direction": "Avoids breaking MTP speculative decoding and losing GPQA accuracy.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Durable decline record only.",
      "closure_basis": "Directly disqualified on verified parameter deficit (no MTP) and equal-budget GPQA drop."
    },
    "K2": {
      "project_objective": "Avoid porting low-bit/LUT/wave32-only kernels that fail MI210 or Zen 5 roofline economics.",
      "implementation_ref": "intake-3684/3685 (RegLUT), 3687/3743 (SealKV/CPTC decode), 3693 (ExLlamaV3 v1.7.1), 3739 (CodeGEMM), 3740 (Decode Late); handoffs/active/quantization-and-low-bit.md.",
      "gap": "RegLUT is batched-ternary-only (1.00-1.10x x86, no AVX-512); CodeGEMM overflows 64 KB LDS; Decode Late is a hardware proposal; CPTC is ALU-bound (0.62x INT4); ExLlamaV3 AMD kernels are wave32-only excluding CDNA.",
      "operational_change": "Decline kernel ports; retain only P2 Q2_0 audit and P4 block-mean offset probe.",
      "benefit_direction": "Saves engineering/GPU time on structurally negative-ROI kernels.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Durable decline record only.",
      "closure_basis": "Hardware arithmetic and code verification rule out all five kernel ports on MI210/Zen 5."
    },
    "K3": {
      "project_objective": "Record from-scratch pretraining-only KV architectures (Ark, WhiteMatter, SWAT) as knowledge-only reference.",
      "implementation_ref": "intake-3711/3530 (Ark), 3712/3713 (WhiteMatter), 3744 (SWAT); handoffs/active/long-context-program.md.",
      "gap": "Ark, WhiteMatter, and SWAT require full from-scratch model pretraining (>100B tokens, outside single-GPU Colab monthly envelope). (PHOTON/Lux/PHOTON Rebuilt moved out of K3 into actionable P4 per 2026-12-08 Addendum #2.)",
      "operational_change": "Knowledge-only closure for pretraining-only architectures only; zero license-based declines remain.",
      "benefit_direction": "Preserves architectural reference while focusing Colab budget on frozen-backbone adapters and drafters.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Durable knowledge record only.",
      "closure_basis": "From-scratch pretraining scale exceeds single-GPU monthly Colab pool."
    },
    "K4": {
      "project_objective": "Keep Qwen4 own-harness RL blocked under HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp) and keep local MI210/EPYC training deferred until kernel parity.",
      "implementation_ref": "handoffs/active/harness-program.md (HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp); 2026-12-08 Addendum #1; w4b-colab-training-reeval.md.",
      "gap": "While Colab training deferral is lifted (now P9), Qwen4 own-harness RL (~6.76 h for 120 steps) remains explicitly blocked by measured -8.00 pp NO_GO regression, and local MI210/EPYC training remains deferred until kernel parity.",
      "operational_change": "Keep own-harness RL declined/blocked until new evidence reverses HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO; route eligible off-host jobs to P9.",
      "benefit_direction": "Prevents spending Colab units on a falsified RL objective while preserving local silicon for kernel parity.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Reopen own-harness RL only if new controlled evidence reverses the -8.00 pp NO_GO.",
      "closure_basis": "Explicitly preserved NO_GO gate per 2026-12-08 Addendum #1."
    },
    "K5": {
      "project_objective": "Decline re-opening phase-split temperature sampling without new primary evidence.",
      "implementation_ref": "intake-3732 (inline @raspy135) + intake-3634 (SmallTide re-encounter); HARNESS-QWEN4-PHASE-SAMPLER-ARM-1 closed DROP on CPU & MI210.",
      "gap": "X Article body is unreadable via public tools; self-replies add no new data beyond already-falsified local phase-sampler arms.",
      "operational_change": "Decline / awaiting_dive record; reopen only if public article body supplies novel mechanism or data.",
      "benefit_direction": "Prevents re-running already-closed DROP experiments.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Durable decline record only.",
      "closure_basis": "Zero new evidence over closed DROP receipts."
    },
    "K6": {
      "project_objective": "Preserve verified re-encounter notes and architectural design references (Octopus-SI-OS, Self-Govern, Freehand, HarnessMM, Anthropic, Matt Might).",
      "implementation_ref": "intake-3719, 3720, plus re-encounters intake-3349, 2652, 2563, 1113; handoffs/active/coordination-and-churn-pipeline.md & harness-program.md.",
      "gap": "Re-encounters carry no new upstream version; DeepMind Self-Govern automated expulsion is unsafe for shared repos without human-set rules; Octopus-SI-OS patterns are borrow-only.",
      "operational_change": "Knowledge-only closure with durable architectural notes.",
      "benefit_direction": "Retains lower-tier harness caveats, deny-by-default sandbox patterns, and human-adjudicated jury insights without redundant tasks.",
      "owner": "handoffs/active/coordination-and-churn-pipeline.md",
      "execution_conditions": "Durable knowledge record only.",
      "closure_basis": "No distinct immediate engineering gap beyond P7/P8."
    },
    "M1": {
      "project_objective": "Monitor looped-LM self-speculation (LoopD, Recurloop, LoopSpec, LoopAhead, FlashLoop) pending a locally viable looped backbone.",
      "implementation_ref": "intake-3706..3709, 3746..3748, 3753..3755; LOOPED-QWEN38-K0-SMOKE closed DEFER (accuracy drop -4.17 to -12.50 pp); handoffs/active/speculative-decoding.md.",
      "gap": "No local looped-transformer model currently passes GPQA/OlympiadBench accuracy parity to justify implementing looped self-speculation.",
      "operational_change": "Durable monitor prose; zero active checkbox.",
      "benefit_direction": "Tracks looped-LM tree/pipeline techniques until a quality-passing looped checkpoint lands.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Reopen only when a looped model passes K0 accuracy parity on local GPQA/OlympiadBench gates.",
      "closure_basis": "Unfired backbone-quality trigger."
    },
    "M2": {
      "project_objective": "Monitor 16-row interleaved Q2_0 microkernel layout on Zen 5 pending 2-bit quality gate clearance.",
      "implementation_ref": "intake-3741 (2-bit dot microkernels); handoffs/active/cpu-decode-roofline-program.md (INF-70).",
      "gap": "Zen 5 16-row interleaved Q2_0 ceiling is at most +3.5% decode / +10.5% prefill and only matters if a 2-bit/IQ2 quant clears local quality gates.",
      "operational_change": "Durable monitor prose; zero active checkbox.",
      "benefit_direction": "Defers microkernel engineering until quality gate justifies 2-bit serving.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "Reopen only after C-L3-Q38FN or Qwen4 2-bit quality gate passes.",
      "closure_basis": "Unfired quality-gate trigger."
    },
    "M3": {
      "project_objective": "Monitor MFlashKV's two-stage stream-ordered submit/finish transfer pattern for DRAM-tier KV spill behind MI210.",
      "implementation_ref": "intake-3694 (MFlashKV); handoffs/active/kv-cache-program.md (RTG-58).",
      "gap": "MFlashKV targets CUDA GPUNetIO / Ascend UDMA NVMe I/O; local MI210 DRAM-tier KV spill is not yet a measured bottleneck.",
      "operational_change": "Durable monitor prose; zero active checkbox.",
      "benefit_direction": "Preserves the transferable async queue-ownership pattern without premature ROCm transport engineering.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Reopen only when RTG-58 KVU measurements show host-DRAM KV transfer stalling MI210 decode.",
      "closure_basis": "Unfired DRAM-tier bottleneck trigger."
    },
    "P9": {
      "project_objective": "Seed and execute a ranked Colab Ultra 20x training backlog (~180-220 G4 GPU-h or ~110 H100 GPU-h/month + $100/mo Cloud credit) returning compact GGUF/safetensors artifacts for local MI210/EPYC validation.",
      "implementation_ref": "intake-3728/3729 (Google AI Ultra 20x); handoffs/active/speculative-decoding.md (DF2-FT-1, DF2-BLOCK16); w4b-colab-training-reeval.md.",
      "gap": "2026-11-24 training deferral is lifted for Colab jobs (local MI210/EPYC training stays deferred until kernel parity), unlocking high-ROI drafter re-alignment, block-16 sweep, FlashHead cluster fit, and conditional distillation.",
      "operational_change": "Run ranked single-GPU Colab jobs with 24h checkpoint/resume: #1 DF2-FT-1 (est. 8-16/21-30 G4-h), #2 FlashHead clusters (est. 2-6 G4-h), #3 DF2-BLOCK16 sweep (est. ~1/16-32 G4-h), #4 PHOTON 27B KV compressor (under P4, est. 12-32 G4-h), #5 conditional DWC vs CD-OPD pilot (est. 8-32 G4-h).",
      "benefit_direction": "Directly improves served 27B DFlash2 agentic acceptance (0.29-0.39 baseline), Qwen4 draft vocab throughput, and 27B long-context KV footprint using off-host Colab compute without consuming local MI210/EPYC silicon.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "NVIDIA/CUDA Colab single-GPU only; 24h checkpoint/resume; stop failed arms early; every returning artifact must pass local MI210/Zen 5 KLD, acceptance, and paired tok/s gates.",
      "closure_basis": "Added per 2026-12-08 Addendum (#1) and Wave-4 w4b audit; Qwen4 own-harness RL stays blocked under K4."
    },
    "M4": {
      "project_objective": "Monitor PHOTON-style learned KV compression for Qwen4-35B-A3B and Splice Training SFT/LoRA (est. 4-12 G4-h) pending upstream triggers.",
      "implementation_ref": "intake-3714/3715/3731 (Qwen4 sparse attn already caps KV reads); intake-3723 (Splice SFT gated on P5 offline replay); handoffs/active/long-context-program.md.",
      "gap": "Qwen4-35B-A3B already uses GDN + sparse attention so KV read bandwidth is not the decode bottleneck; Splice Training SFT should not spend Colab hours unless P5 offline replay beats tuned n-gram.",
      "operational_change": "Durable monitor prose; zero active checkbox.",
      "benefit_direction": "Focuses Month-1 Colab pool on Qwen3.8-27B KV compression (P4) and high-ROI drafters (P9).",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Reopen Qwen4 compressor when KV capacity or indexer scan limits Qwen4; reopen Splice SFT if P5 offline replay shows material lift over tuned n-gram.",
      "closure_basis": "Unfired bottleneck / replay triggers per Wave-4 w4a/w4b."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "S01",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md",
      "implementation_ref": "epyc-inference-research:scripts/benchmark/",
      "mechanism": "QWEN4-MTP-1207-BENCH-1",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Download ggml-org Qwen4-35B-A3B 1207 MTP Q8_0 (26cf4dec...) alongside the pinned pre-1207 file (665a2bdf..., without overwriting QWEN4-35B-LINEUP-SWAP-PACKAGE-1",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-01"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P1."
    },
    {
      "scan_id": "S02",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d01-llamacpp-aiter-exl3.md research/deep-dives/intake-20261208-dec8/w2a-prs-and-gufo.md research/deep-dives/intake-20261208-dec8/w3a-dflash-gist-and-parakeet.md",
      "implementation_ref": "epyc-llama:src/models/qwen4exp.cpp",
      "mechanism": "QWEN4-DFLASH-TAP-SOURCE-1",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Add a per-draft DFlash2 layer-input tap selector (mean vs attn_mix via GGUF metadata + CLI flag, defaulting to mean so incoai Flash-Next stays byte-identical) i",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-02"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P1."
    },
    {
      "scan_id": "S03",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md research/deep-dives/intake-20261208-dec8/w2a-prs-and-gufo.md",
      "implementation_ref": "epyc-inference-research:scripts/benchmark/",
      "mechanism": "QWEN4-FLASHHEAD-OFFLINE-SCREEN-1",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Run an offline draft-head cluster-containment screen on saved Qwen4 draft hidden states comparing FlashHead clustered vocabulary lookup against top-65536 draft ",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-03"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P1."
    },
    {
      "scan_id": "S04",
      "source_ref": "research/deep-dives/intake-20261208-dec8/w2b-lowbit-and-offload.md",
      "implementation_ref": "epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu",
      "mechanism": "HIP-Q2-0-PLACEMENT-AUDIT-1",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "Inspect MI210 load logs on champion (184b8c9 / 4db1a4c) for GSQ-IQ3_XXS to confirm whether its 38 Q2_0 tensors (30 ffn_down_exps, 6.59 GiB) fell back to CPU due",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-04"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P2."
    },
    {
      "scan_id": "S05",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d01-llamacpp-aiter-exl3.md research/deep-dives/intake-20261208-dec8/d10-photon-basalt-hc-overlap.md",
      "implementation_ref": "epyc-llama:ggml/src/ggml-alloc.c, epyc-llama:ggml/src/ggml-cuda/topk-moe-asm-gfx90a.cu",
      "mechanism": "QWEN4-HC-OVERLAP-AND-ALLOC-GUARD-1",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "Add adversarial regression tests covering (a) ggml-alloc HC row-write overlap across 1965/2048/2222/4096/8192-tok ubatch boundaries (Basalt v0.7.1 failure class",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-05"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P2."
    },
    {
      "scan_id": "S06",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d02-qwen4fast-playbook.md research/deep-dives/intake-20261208-dec8/w2a-prs-and-gufo.md",
      "implementation_ref": "epyc-inference-research:scripts/benchmark/",
      "mechanism": "KLD-LONG-HORIZON-2K-DRIFT-GATE-1",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "Measure paired short (24-128 tok) vs long-horizon (2,048+ tok) mean/max KLD on MI210 Qwen4 Q8_0 vs F16/BF16 reference to verify our KLD gate catches late-contex",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-06"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P2."
    },
    {
      "scan_id": "S07",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d02-qwen4fast-playbook.md",
      "implementation_ref": "epyc-inference-research:scripts/benchmark/",
      "mechanism": "QWEN4-LMHEAD-CS-AND-PLE-PROBE-1",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "Run a bounded MI210 + Zen 5 feasibility screen of (a) exact Cauchy-Schwarz row-norm top-k pruning over Qwen4 lm_head (bit-exact greedy vs full matmul) and (b) Q",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-07"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P2."
    },
    {
      "scan_id": "S08",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d03-reglut-cpu-expert-offload.md research/deep-dives/intake-20261208-dec8/w2b-lowbit-and-offload.md",
      "implementation_ref": "epyc-inference-research:scripts/benchmark/",
      "mechanism": "C24-CPUSHARE-IDLE-GAP-AND-SYNC-PROBE-1",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "application": "Add a CPU idle-gap control and host-device sync-overhead timing break-out to C24-MOE-CACHE-CPUSHARE-SMOKE to test whether GPU-phase idle gaps or sync cost (>15.",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-08"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P3."
    },
    {
      "scan_id": "S09",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d04-sealkv-jetqsparse.md research/deep-dives/intake-20261208-dec8/w2c-kv-and-abliteration.md",
      "implementation_ref": "epyc-inference-research:scripts/benchmark/",
      "mechanism": "KVQ-SEALKV-BLOCK-MEAN-OFFSET-PROBE-1",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Run an offline per-channel across-token block-mean offset subtraction probe on saved Qwen4/27B KV activations prior to q4_0/q4_1 quantization (extending closed ",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-09"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P4."
    },
    {
      "scan_id": "S10",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d04-sealkv-jetqsparse.md research/deep-dives/intake-20261208-dec8/d09-memento-ark-whitematter.md",
      "implementation_ref": "epyc-root:handoffs/active/long-context-program.md",
      "mechanism": "INF59-AGGREGATION-AND-NONTERM-GATE-1",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Add a multi-fact aggregation task and unfinished-episode (non-termination) rate metric to the INF-59 / QSA long-context quality gate (per Jet-QSparse failure mo",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-10"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P4."
    },
    {
      "scan_id": "S11",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d08-looped-lm-speculation.md",
      "implementation_ref": "epyc-llama:ggml/src/ggml-cuda/mmvq.cu",
      "mechanism": "SPEC-WIDTH-468-AND-DETREND-PROBE-1",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Run a bounded MI210 verify-width {4, 6, 8} plateau probe anchored on the verified mmvq.cu:727 4->5 MMVQ/MMQ crossover, and incorporate SPIRIT-style prefix-lengt",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-11"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P5."
    },
    {
      "scan_id": "S12",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d11-splice-recycling-cdopd-colab.md research/deep-dives/intake-20261208-dec8/w2d-loop-and-drafter-routing.md research/deep-dives/intake-20261208-dec8/w3b-loop-and-banditspec-repos.md",
      "implementation_ref": "epyc-orchestrator:src/backends/llama_wire/payloads.py",
      "mechanism": "SPEC-SPLICE-AND-BANDIT-OFFLINE-REPLAY-1",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Replay retained frontdoor coding and research traces offline on Zen 5 comparing tuned n-gram/suffix drafters against Splice copy spans and a probe-free cost-awa",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-12"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P5."
    },
    {
      "scan_id": "S13",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d05-mflashkv-tstt-qwenaudiojev.md research/deep-dives/intake-20261208-dec8/w2a-prs-and-gufo.md research/deep-dives/intake-20261208-dec8/w3a-dflash-gist-and-parakeet.md",
      "implementation_ref": "epyc-root:handoffs/active/speech-and-multimodal.md",
      "mechanism": "STT-TSTT-PARAKEET-ZEN5-PARITY-1",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "Evaluate tstt (--quant q8 --fold-ln) with Parakeet-110M on Zen 5 CPU against local parakeet.cpp (verifying both TDT duration-0 loop guards and normalized WER on",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-13"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P6."
    },
    {
      "scan_id": "S14",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d05-mflashkv-tstt-qwenaudiojev.md",
      "implementation_ref": "epyc-orchestrator:scripts/",
      "mechanism": "EVL14-JUDGE-ORDER-SWAP-AUDIT-1",
      "consumer": "handoffs/active/eval-tower-program.md",
      "application": "Add randomized answer-order A/B swap and tie-retention checks to pairwise LLM/audio judge harnesses under EVL-14 scoring infrastructure (grounded in Qwen-Audio-",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-14"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P6."
    },
    {
      "scan_id": "S15",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md",
      "implementation_ref": "epyc-orchestrator:tests/",
      "mechanism": "RTG09-RM3-POOL-BEST-AND-SHUFFLE-CONTROL-1",
      "consumer": "handoffs/active/routing-program.md",
      "application": "Add RouteMatrix's training-selected best-single-model and share-preserving shuffle baselines to offline RM-3 Pareto promotion and RC-6a routing replay tests (ze",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-15"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P7."
    },
    {
      "scan_id": "S16",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md",
      "implementation_ref": "epyc-root:handoffs/active/eval-tower-program.md",
      "mechanism": "EVL14-SKILL-AB-SIMPLE-REWRITE-CONTROL-1",
      "consumer": "handoffs/active/eval-tower-program.md",
      "application": "Require paired no-skill, original-skill, and simple-rewrite baselines plus held-out item checks and token-cost accounting in any skill-bank optimization benchma",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-16"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P7."
    },
    {
      "scan_id": "S17",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d07-abliteration-glp-weightless.md research/deep-dives/intake-20261208-dec8/w2c-kv-and-abliteration.md",
      "implementation_ref": "epyc-llama:src/models/qwen4exp.cpp",
      "mechanism": "OP-ABLITERATION-GLP-K1-EXCEPTION-1",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Operator decides whether to keep Dec 7 K1 exclusion (declining runtime GLP projection with zero compute) or grant a bounded exception for an isolated, tool-free",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-17"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P8."
    },
    {
      "scan_id": "S18",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md research/deep-dives/intake-20261208-dec8/w2a-prs-and-gufo.md",
      "implementation_ref": "epyc-root:.claude/skills/research-intake/SKILL.md",
      "mechanism": "OP-RESEARCH-INTAKE-DEPTH-REFINEMENTS-1",
      "consumer": "handoffs/active/reviewer-control-plane.md",
      "application": "Operator selects which of the 4 balanced research-depth refinements to adopt into .claude/skills/research-intake/SKILL.md while preserving full Literature Expan",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-18"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P8."
    },
    {
      "scan_id": "S19",
      "source_ref": "research/deep-dives/intake-20261208-dec8/w4a-photon-lux-rebuilt-code.md",
      "implementation_ref": "epyc-inference-research:scripts/benchmark/",
      "mechanism": "INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Adapt Lux@797e992c2 (usable personal non-commercial code) KV pooling math on captured Qwen3.8-27B 16 full-attention layer KV activations (CPU-first offline base",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-19"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P4."
    },
    {
      "scan_id": "S20",
      "source_ref": "research/deep-dives/intake-20261208-dec8/w4a-photon-lux-rebuilt-code.md research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md",
      "implementation_ref": "epyc-llama:src/llama-memory-hybrid.cpp, epyc-inference-research:scripts/benchmark/",
      "mechanism": "COLAB-PHOTON-KV-COMPRESSOR-27B-1",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Train a PHOTON-style learned KV compressor (using Lux@797e992c2 trainer math, ~10:1 chunk ratio + local window + landmarks) on Google AI Ultra 20x Colab against",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-20"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P4."
    },
    {
      "scan_id": "S21",
      "source_ref": "research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md",
      "implementation_ref": "epyc-root:handoffs/active/speculative-decoding.md, epyc-inference-research:scripts/benchmark/",
      "mechanism": "COLAB-DF2-FT1-REALIGN-PILOT-1",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Colab Ultra 20x Rank #1: Execute DF2-FT-1 (27B DFlash2 KL re-alignment pilot on served agentic traffic, target frozen; estimate: 8-16 G4 GPU-h pilot / 21-30 GPU",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-21"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P9."
    },
    {
      "scan_id": "S22",
      "source_ref": "research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md",
      "implementation_ref": "epyc-root:handoffs/active/speculative-decoding.md, epyc-inference-research:scripts/benchmark/",
      "mechanism": "COLAB-DF2-BLOCK16-SWEEP-1",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Colab Ultra 20x Rank #2/#3: Run DF2-BLOCK16 drafter first sweep on Colab Ultra 20x (estimate: ~1 G4 GPU-h initial sweep; 16-32 G4 GPU-h full block-16 run if swe",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-22"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P9."
    },
    {
      "scan_id": "S23",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md",
      "implementation_ref": "epyc-inference-research:scripts/benchmark/",
      "mechanism": "COLAB-FLASHHEAD-QWEN4-CLUSTER-FIT-1",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Colab Ultra 20x Rank #2: Fit FlashHead-style cluster centroids for the Qwen4-35B-A3B MTP / DFlash2 draft head on Colab Ultra 20x (estimate: 2-6 G4 GPU-h, single",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-23"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P9."
    },
    {
      "scan_id": "S24",
      "source_ref": "research/deep-dives/intake-20261208-dec8/d11-splice-recycling-cdopd-colab.md research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md",
      "implementation_ref": "epyc-inference-research:scripts/benchmark/",
      "mechanism": "COLAB-DISTILL-DWC-CDOPD-PILOT-1",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Colab Ultra 20x Conditional Rank #4/#7: Run a budget-matched Colab distillation pilot comparing DWC restricted-KL (intake-3645, estimate: 8-16 G4 GPU-h) vs CD-O",
      "disposition": "actionable",
      "ledger_ids": [
        "D8-24"
      ],
      "basis": "Grounded in Stage-2 Waves 1-4 verified findings + 2026-12-08 Addendum; mapped to P9."
    },
    {
      "scan_id": "S25",
      "source_ref": "intake-3700",
      "implementation_ref": "handoffs/active/speculative-decoding.md",
      "mechanism": "K1",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Decline OBLITERATED weight swap (missing 858.6M-param MTP block, GPQA 143->135/198, no enable_thinking).",
      "disposition": "declined",
      "ledger_ids": [
        "D8-25"
      ],
      "basis": "Directly disqualified on verified parameter deficit (no MTP) and equal-budget GPQA drop."
    },
    {
      "scan_id": "S26",
      "source_ref": "intake-3684,3685,3687,3693,3739,3740,3743",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md",
      "mechanism": "K2",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "Decline RegLUT, CodeGEMM, Decode Late, SealKV/CPTC decode kernels, and ExLlamaV3 v1.7.1 wave32-only ports on MI210/Zen 5.",
      "disposition": "declined",
      "ledger_ids": [
        "D8-26"
      ],
      "basis": "Hardware arithmetic and code verification rule out all five kernel ports on MI210/Zen 5."
    },
    {
      "scan_id": "S27",
      "source_ref": "intake-3711..3713,3744",
      "implementation_ref": "handoffs/active/long-context-program.md",
      "mechanism": "K3",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Close Ark, WhiteMatter, and SWAT as knowledge-only (from-scratch pretraining only; PHOTON/Lux/PHOTON-Rebuilt promoted to P4).",
      "disposition": "context-only",
      "ledger_ids": [
        "D8-27"
      ],
      "basis": "From-scratch pretraining scale exceeds single-GPU monthly Colab pool."
    },
    {
      "scan_id": "S28",
      "source_ref": "handoffs/active/harness-program.md",
      "implementation_ref": "handoffs/active/harness-program.md",
      "mechanism": "K4",
      "consumer": "handoffs/active/harness-program.md",
      "application": "Keep Qwen4 own-harness RL blocked by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp) and keep local MI210/EPYC training deferred until kernel parity.",
      "disposition": "declined",
      "ledger_ids": [
        "D8-28"
      ],
      "basis": "Explicitly preserved NO_GO gate per 2026-12-08 Addendum #1."
    },
    {
      "scan_id": "S29",
      "source_ref": "intake-3732,3634",
      "implementation_ref": "handoffs/active/harness-program.md",
      "mechanism": "K5",
      "consumer": "handoffs/active/harness-program.md",
      "application": "Decline SmallTide phase-temperature re-encounter (no new evidence over closed DROP receipts).",
      "disposition": "declined",
      "ledger_ids": [
        "D8-29"
      ],
      "basis": "Zero new evidence over closed DROP receipts."
    },
    {
      "scan_id": "S30",
      "source_ref": "intake-3719,3720,3349,2652,2563,1113",
      "implementation_ref": "handoffs/active/coordination-and-churn-pipeline.md",
      "mechanism": "K6",
      "consumer": "handoffs/active/coordination-and-churn-pipeline.md",
      "application": "Record Self-Govern jury caution, Octopus-SI-OS borrow-only patterns, and requested re-encounters as knowledge-only.",
      "disposition": "context-only",
      "ledger_ids": [
        "D8-30"
      ],
      "basis": "No distinct immediate engineering gap beyond P7/P8."
    },
    {
      "scan_id": "S31",
      "source_ref": "intake-3706..3709,3746..3748,3753..3755",
      "implementation_ref": "handoffs/active/speculative-decoding.md",
      "mechanism": "M1",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Monitor looped-LM self-speculation (and conditional Colab LoopD/LoopAhead drafters) until a looped checkpoint passes local K0 accuracy parity.",
      "disposition": "context-only",
      "ledger_ids": [
        "D8-31"
      ],
      "basis": "Unfired backbone-quality trigger."
    },
    {
      "scan_id": "S32",
      "source_ref": "intake-3741",
      "implementation_ref": "handoffs/active/cpu-decode-roofline-program.md",
      "mechanism": "M2",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "Monitor Zen 5 16-row interleaved Q2_0 layout until 2-bit quality gate clears.",
      "disposition": "context-only",
      "ledger_ids": [
        "D8-32"
      ],
      "basis": "Unfired quality-gate trigger."
    },
    {
      "scan_id": "S33",
      "source_ref": "intake-3694",
      "implementation_ref": "handoffs/active/kv-cache-program.md",
      "mechanism": "M3",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "Monitor MFlashKV stream-ordered submit/finish batching until MI210 DRAM-tier KV spill becomes a measured bottleneck.",
      "disposition": "context-only",
      "ledger_ids": [
        "D8-33"
      ],
      "basis": "Unfired DRAM-tier bottleneck trigger."
    },
    {
      "scan_id": "S34",
      "source_ref": "intake-3714,3715,3723,3731",
      "implementation_ref": "handoffs/active/long-context-program.md",
      "mechanism": "M4",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Monitor Qwen4-35B-A3B KV compressor (sparse attn already caps KV reads) and Colab Splice SFT (gated on P5 offline replay).",
      "disposition": "context-only",
      "ledger_ids": [
        "D8-34"
      ],
      "basis": "Unfired bottleneck / replay triggers per Wave-4 w4a/w4b."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "D8-01",
      "source": "research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md",
      "action": "Download ggml-org Qwen4-35B-A3B 1207 MTP Q8_0 (26cf4dec...) alongside the pinned pre-1207 file (665a2bdf..., without overwriting QWEN4-35B-LINEUP-SWAP-PACKAGE-1), measure paired k={1,2,3,4} acceptance and tok/s ABBA on Zen 5 48T and MI210 np={1,4,8}, and reconcile the Zen 5 top-65536 70.13%->66.46% acceptance-log conflict.",
      "terminal_mapping": "P1 / QWEN4-MTP-1207-BENCH-1"
    },
    {
      "ledger_id": "D8-02",
      "source": "research/deep-dives/intake-20261208-dec8/d01-llamacpp-aiter-exl3.md",
      "action": "Add a per-draft DFlash2 layer-input tap selector (mean vs attn_mix via GGUF metadata + CLI flag, defaulting to mean so incoai Flash-Next stays byte-identical) in experimental src/models/qwen4exp.cpp, verify single-stream bit-identity, and run a paired mean vs attn_mix acceptance screen before any RadixArk Qwen4 DFlash2 trial.",
      "terminal_mapping": "P1 / QWEN4-DFLASH-TAP-SOURCE-1"
    },
    {
      "ledger_id": "D8-03",
      "source": "research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md",
      "action": "Run an offline draft-head cluster-containment screen on saved Qwen4 draft hidden states comparing FlashHead clustered vocabulary lookup against top-65536 draft vocab on Zen 5 (keeping verify head exact; no MI210 kernel work until containment and gather-cost math pass).",
      "terminal_mapping": "P1 / QWEN4-FLASHHEAD-OFFLINE-SCREEN-1"
    },
    {
      "ledger_id": "D8-04",
      "source": "research/deep-dives/intake-20261208-dec8/w2b-lowbit-and-offload.md",
      "action": "Inspect MI210 load logs on champion (184b8c9 / 4db1a4c) for GSQ-IQ3_XXS to confirm whether its 38 Q2_0 tensors (30 ffn_down_exps, 6.59 GiB) fell back to CPU due to absent HIP Q2_0 support, and if confirmed, mark Dec 7 35.13 vs 67.24 t/s MI210 result confounded and scope a HIP Q2_0 kernel follow-on.",
      "terminal_mapping": "P2 / HIP-Q2-0-PLACEMENT-AUDIT-1"
    },
    {
      "ledger_id": "D8-05",
      "source": "research/deep-dives/intake-20261208-dec8/d01-llamacpp-aiter-exl3.md",
      "action": "Add adversarial regression tests covering (a) ggml-alloc HC row-write overlap across 1965/2048/2222/4096/8192-tok ubatch boundaries (Basalt v0.7.1 failure class), (b) all-NaN row sentinel safety on gfx90a asm top-k (AITER e62e1a7), and (c) an explicit rebase guard requiring PR #34030 view-parent reuse before any upstream PR #33721 sync.",
      "terminal_mapping": "P2 / QWEN4-HC-OVERLAP-AND-ALLOC-GUARD-1"
    },
    {
      "ledger_id": "D8-06",
      "source": "research/deep-dives/intake-20261208-dec8/d02-qwen4fast-playbook.md",
      "action": "Measure paired short (24-128 tok) vs long-horizon (2,048+ tok) mean/max KLD on MI210 Qwen4 Q8_0 vs F16/BF16 reference to verify our KLD gate catches late-context quant accumulation drift (alesha-pro@8ae16c8 reported 0.0033->0.217 KL jump at 2,048 tokens).",
      "terminal_mapping": "P2 / KLD-LONG-HORIZON-2K-DRIFT-GATE-1"
    },
    {
      "ledger_id": "D8-07",
      "source": "research/deep-dives/intake-20261208-dec8/d02-qwen4fast-playbook.md",
      "action": "Run a bounded MI210 + Zen 5 feasibility screen of (a) exact Cauchy-Schwarz row-norm top-k pruning over Qwen4 lm_head (bit-exact greedy vs full matmul) and (b) Qwen4 PLE table placement (VRAM vs pinned host RAM zero-copy over PCIe vs NPS4 DRAM).",
      "terminal_mapping": "P2 / QWEN4-LMHEAD-CS-AND-PLE-PROBE-1"
    },
    {
      "ledger_id": "D8-08",
      "source": "research/deep-dives/intake-20261208-dec8/d03-reglut-cpu-expert-offload.md",
      "action": "Add a CPU idle-gap control and host-device sync-overhead timing break-out to C24-MOE-CACHE-CPUSHARE-SMOKE to test whether GPU-phase idle gaps or sync cost (>15.5 us/layer threshold per KIWI) contribute to the cpu-share slowdown on single-socket EPYC + MI210.",
      "terminal_mapping": "P3 / C24-CPUSHARE-IDLE-GAP-AND-SYNC-PROBE-1"
    },
    {
      "ledger_id": "D8-09",
      "source": "research/deep-dives/intake-20261208-dec8/d04-sealkv-jetqsparse.md",
      "action": "Run an offline per-channel across-token block-mean offset subtraction probe on saved Qwen4/27B KV activations prior to q4_0/q4_1 quantization (extending closed NEW-15 without adding SealKV's 128 KiB LUT or CPTC decode kernel).",
      "terminal_mapping": "P4 / KVQ-SEALKV-BLOCK-MEAN-OFFSET-PROBE-1"
    },
    {
      "ledger_id": "D8-10",
      "source": "research/deep-dives/intake-20261208-dec8/d04-sealkv-jetqsparse.md",
      "action": "Add a multi-fact aggregation task and unfinished-episode (non-termination) rate metric to the INF-59 / QSA long-context quality gate (per Jet-QSparse failure mode), and pre-register a post-EA-POOL-SCREEN whole-position MEMENTO scorer comparison.",
      "terminal_mapping": "P4 / INF59-AGGREGATION-AND-NONTERM-GATE-1"
    },
    {
      "ledger_id": "D8-11",
      "source": "research/deep-dives/intake-20261208-dec8/d08-looped-lm-speculation.md",
      "action": "Run a bounded MI210 verify-width {4, 6, 8} plateau probe anchored on the verified mmvq.cu:727 4->5 MMVQ/MMQ crossover, and incorporate SPIRIT-style prefix-length de-trending plus confidence bounds into the CAFE-3 adaptive width controller spec.",
      "terminal_mapping": "P5 / SPEC-WIDTH-468-AND-DETREND-PROBE-1"
    },
    {
      "ledger_id": "D8-12",
      "source": "research/deep-dives/intake-20261208-dec8/d11-splice-recycling-cdopd-colab.md",
      "action": "Replay retained frontdoor coding and research traces offline on Zen 5 comparing tuned n-gram/suffix drafters against Splice copy spans and a probe-free cost-aware UCB drafter selector (committed tok/s reward per BanditSpec@4e6dd869) before any server-side per-request speculative.type plumbing.",
      "terminal_mapping": "P5 / SPEC-SPLICE-AND-BANDIT-OFFLINE-REPLAY-1"
    },
    {
      "ledger_id": "D8-13",
      "source": "research/deep-dives/intake-20261208-dec8/d05-mflashkv-tstt-qwenaudiojev.md",
      "action": "Evaluate tstt (--quant q8 --fold-ln) with Parakeet-110M on Zen 5 CPU against local parakeet.cpp (verifying both TDT duration-0 loop guards and normalized WER on clean/noisy/long clips) and MI210 whisper.cpp RTF/VRAM offload before considering AVX-512 VNNI kernels or Qwen-Audio-Jev-Tiny VAD.",
      "terminal_mapping": "P6 / STT-TSTT-PARAKEET-ZEN5-PARITY-1"
    },
    {
      "ledger_id": "D8-14",
      "source": "research/deep-dives/intake-20261208-dec8/d05-mflashkv-tstt-qwenaudiojev.md",
      "action": "Add randomized answer-order A/B swap and tie-retention checks to pairwise LLM/audio judge harnesses under EVL-14 scoring infrastructure (grounded in Qwen-Audio-Jev 15/32 vs 32/32 order-flip evidence).",
      "terminal_mapping": "P6 / EVL14-JUDGE-ORDER-SWAP-AUDIT-1"
    },
    {
      "ledger_id": "D8-15",
      "source": "research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md",
      "action": "Add RouteMatrix's training-selected best-single-model and share-preserving shuffle baselines to offline RM-3 Pareto promotion and RC-6a routing replay tests (zero live stack changes).",
      "terminal_mapping": "P7 / RTG09-RM3-POOL-BEST-AND-SHUFFLE-CONTROL-1"
    },
    {
      "ledger_id": "D8-16",
      "source": "research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md",
      "action": "Require paired no-skill, original-skill, and simple-rewrite baselines plus held-out item checks and token-cost accounting in any skill-bank optimization benchmark (per SkillsBench 2612.08318v1).",
      "terminal_mapping": "P7 / EVL14-SKILL-AB-SIMPLE-REWRITE-CONTROL-1"
    },
    {
      "ledger_id": "D8-17",
      "source": "research/deep-dives/intake-20261208-dec8/d07-abliteration-glp-weightless.md",
      "action": "Operator decides whether to keep Dec 7 K1 exclusion (declining runtime GLP projection with zero compute) or grant a bounded exception for an isolated, tool-free qwen4exp.cpp post-HC GLP projection prototype (alpha=0 bit-exact 0.000000 KLD, alpha=1 benign KLD + MTP k=2/3 delta + Fool's Gold correctness/degeneracy suite; OBLITERATED weight swap already declined).",
      "terminal_mapping": "P8 / OP-ABLITERATION-GLP-K1-EXCEPTION-1"
    },
    {
      "ledger_id": "D8-18",
      "source": "research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md",
      "action": "Operator selects which of the 4 balanced research-depth refinements to adopt into .claude/skills/research-intake/SKILL.md while preserving full Literature Expansion breadth and 4-wave auto-expansion: (i) open every Stage-2 dive brief with 3 framing questions (one idea / its edge / single result that would move it); (ii) run an ADDITIONAL deeper pass on the top 1-2 ranked intakes after normal sweeps (never replacing breadth); (iii) continue auto-expanding dive-surfaced sources but rank and label tangents as 'tangent' so they feed the KB without steering the plan; (iv) apply 'would it say more with half the directions?' only to Stage-3 actionables, never to ingestion/expansion. (Withdrawn: non-expanded 'parked tangents' and any depth-first variant replacing breadth.)",
      "terminal_mapping": "P8 / OP-RESEARCH-INTAKE-DEPTH-REFINEMENTS-1"
    },
    {
      "ledger_id": "D8-19",
      "source": "research/deep-dives/intake-20261208-dec8/w4a-photon-lux-rebuilt-code.md",
      "action": "Adapt Lux@797e992c2 (usable personal non-commercial code) KV pooling math on captured Qwen3.8-27B 16 full-attention layer KV activations (CPU-first offline baseline, gated on reading EA-POOL-SCREEN), plus optional PHOTON-Rebuilt@efd1df053 recall-only vs latent+recall shim comparison to separate retrieval copy-back from KV pooling.",
      "terminal_mapping": "P4 / INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1"
    },
    {
      "ledger_id": "D8-20",
      "source": "research/deep-dives/intake-20261208-dec8/w4a-photon-lux-rebuilt-code.md",
      "action": "Train a PHOTON-style learned KV compressor (using Lux@797e992c2 trainer math, ~10:1 chunk ratio + local window + landmarks) on Google AI Ultra 20x Colab against frozen Qwen3.8-27B 16 full-attention layers only (estimate: 12-32 G4 GPU-h, 24h checkpoint/resume), returning compact compressor weights (qwen-kv-compressor.safetensors) for local MI210/Zen 5 KLD, LongBench/RULER, and decode tok/s validation via post-prefill cache rewrite (forward-porting per-cell bias from 379bf8695).",
      "terminal_mapping": "P4 / COLAB-PHOTON-KV-COMPRESSOR-27B-1"
    },
    {
      "ledger_id": "D8-21",
      "source": "research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md",
      "action": "Colab Ultra 20x Rank #1: Execute DF2-FT-1 (27B DFlash2 KL re-alignment pilot on served agentic traffic, target frozen; estimate: 8-16 G4 GPU-h pilot / 21-30 GPU-h full + regen, 24h checkpoint/resume), returning df2-ft1-*-Q8_0.gguf drafter weights for local MI210 + Zen 5 validation (KLD <= 0.005, :8083 temp-1 agentic acceptance lift over 0.29-0.39 baseline, paired ABBA decode tok/s).",
      "terminal_mapping": "P9 / COLAB-DF2-FT1-REALIGN-PILOT-1"
    },
    {
      "ledger_id": "D8-22",
      "source": "research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md",
      "action": "Colab Ultra 20x Rank #2/#3: Run DF2-BLOCK16 drafter first sweep on Colab Ultra 20x (estimate: ~1 G4 GPU-h initial sweep; 16-32 G4 GPU-h full block-16 run if sweep clears, 24h checkpoint/resume), returning df2-block16-Q8_0.gguf (with explicit dflash.block_size=16) for local MI210 + Zen 5 acceptance, KLD, and paired tok/s validation.",
      "terminal_mapping": "P9 / COLAB-DF2-BLOCK16-SWEEP-1"
    },
    {
      "ledger_id": "D8-23",
      "source": "research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md",
      "action": "Colab Ultra 20x Rank #2: Fit FlashHead-style cluster centroids for the Qwen4-35B-A3B MTP / DFlash2 draft head on Colab Ultra 20x (estimate: 2-6 G4 GPU-h, single session), returning qwen4-mtp-clusters.safetensors for local Zen 5 + MI210 draft acceptance and prefill/decode tok/s validation (verify head kept exact).",
      "terminal_mapping": "P9 / COLAB-FLASHHEAD-QWEN4-CLUSTER-FIT-1"
    },
    {
      "ledger_id": "D8-24",
      "source": "research/deep-dives/intake-20261208-dec8/d11-splice-recycling-cdopd-colab.md",
      "action": "Colab Ultra 20x Conditional Rank #4/#7: Run a budget-matched Colab distillation pilot comparing DWC restricted-KL (intake-3645, estimate: 8-16 G4 GPU-h) vs CD-OPD causal step selection (intake-3727, estimate: 16-32 G4 GPU-h, noting 56.8% top-1 causal selector precision) on a small drafter/student, returning Q8_0 GGUF artifacts for local Zen 5 + MI210 KLD and acceptance/eval validation after Ranks #1-#3.",
      "terminal_mapping": "P9 / COLAB-DISTILL-DWC-CDOPD-PILOT-1"
    },
    {
      "ledger_id": "D8-25",
      "source": "intake-3700",
      "action": "Decline OBLITERATED weight swap (missing 858.6M-param MTP block, GPQA 143->135/198, no enable_thinking).",
      "terminal_mapping": "declined: K1"
    },
    {
      "ledger_id": "D8-26",
      "source": "intake-3684,3685,3687,3693,3739,3740,3743",
      "action": "Decline RegLUT, CodeGEMM, Decode Late, SealKV/CPTC decode kernels, and ExLlamaV3 v1.7.1 wave32-only ports on MI210/Zen 5.",
      "terminal_mapping": "declined: K2"
    },
    {
      "ledger_id": "D8-27",
      "source": "intake-3711..3713,3744",
      "action": "Close Ark, WhiteMatter, and SWAT as knowledge-only (from-scratch pretraining only; PHOTON/Lux/PHOTON-Rebuilt promoted to P4).",
      "terminal_mapping": "knowledge_only: K3"
    },
    {
      "ledger_id": "D8-28",
      "source": "handoffs/active/harness-program.md",
      "action": "Keep Qwen4 own-harness RL blocked by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp) and keep local MI210/EPYC training deferred until kernel parity.",
      "terminal_mapping": "declined: K4"
    },
    {
      "ledger_id": "D8-29",
      "source": "intake-3732,3634",
      "action": "Decline SmallTide phase-temperature re-encounter (no new evidence over closed DROP receipts).",
      "terminal_mapping": "declined: K5"
    },
    {
      "ledger_id": "D8-30",
      "source": "intake-3719,3720,3349,2652,2563,1113",
      "action": "Record Self-Govern jury caution, Octopus-SI-OS borrow-only patterns, and requested re-encounters as knowledge-only.",
      "terminal_mapping": "knowledge_only: K6"
    },
    {
      "ledger_id": "D8-31",
      "source": "intake-3706..3709,3746..3748,3753..3755",
      "action": "Monitor looped-LM self-speculation (and conditional Colab LoopD/LoopAhead drafters) until a looped checkpoint passes local K0 accuracy parity.",
      "terminal_mapping": "monitor: M1"
    },
    {
      "ledger_id": "D8-32",
      "source": "intake-3741",
      "action": "Monitor Zen 5 16-row interleaved Q2_0 layout until 2-bit quality gate clears.",
      "terminal_mapping": "monitor: M2"
    },
    {
      "ledger_id": "D8-33",
      "source": "intake-3694",
      "action": "Monitor MFlashKV stream-ordered submit/finish batching until MI210 DRAM-tier KV spill becomes a measured bottleneck.",
      "terminal_mapping": "monitor: M3"
    },
    {
      "ledger_id": "D8-34",
      "source": "intake-3714,3715,3723,3731",
      "action": "Monitor Qwen4-35B-A3B KV compressor (sparse attn already caps KV reads) and Colab Splice SFT (gated on P5 offline replay).",
      "terminal_mapping": "monitor: M4"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "ts": "2026-12-08T08:36:13Z",
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Executed 3 Stage-2 waves (52 Wave 1 + 16 Wave 2 + 7 Wave 3 = 75 new entries, 248 raw-anchored marks; Wave 3 surfaced only 1 non-dup upstream PyTorch dependency declined explicitly)."
    },
    {
      "seq": 2,
      "stage": 1,
      "ts": "2026-12-08T08:36:13Z",
      "verbatim": "Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Applied across all 18 deep-dive reports; surfaced missing HIP Q2_0 coverage (P2), verified mmvq.cu:727 4->5 crossover (P5), and filtered out LDS/ALU-negative kernels (K2)."
    },
    {
      "seq": 3,
      "stage": 1,
      "ts": "2026-12-08T08:36:13Z",
      "verbatim": "Value: INF-50 DFlash2 on Qwen4 — find which tap our draft uses; candidate fork pick.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Verified local qwen4exp.cpp hard-codes mean (correct for incoai Flash-Next, wrong for RadixArk attn_mix); planned QWEN4-DFLASH-TAP-SOURCE-1."
    },
    {
      "seq": 4,
      "stage": 1,
      "ts": "2026-12-08T08:36:13Z",
      "verbatim": "Value: gate for QWEN4-35B-LINEUP-SWAP-PACKAGE-1 and INF-50; re-measure k=2/3 acceptance on CPU 48T and MI210 np4/np8; pin the second commit.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Verified local MTP Q8_0 (665a2bdf) is pre-1207 and c93e56b is README-only; planned QWEN4-MTP-1207-BENCH-1 alongside without overwriting pinned file."
    },
    {
      "seq": 5,
      "stage": 1,
      "ts": "2026-12-08T08:36:13Z",
      "verbatim": "Value: the operator wants abliteration only if MTP gains and quality are kept. Expected outcome: no swap to OBLITERATED; GLP only as an opt-in per-request lane, without tool or shell access unless the operator decides otherwise.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "OBLITERATED declined under K1 (missing 858.6M-param MTP block, GPQA 143->135/198); optional isolated tool-free GLP hook gated on operator K1 exception under P8."
    },
    {
      "seq": 6,
      "stage": 1,
      "ts": "2026-12-08T08:36:13Z",
      "verbatim": "Value: INF-59 long-context; audit our HC fusions for the same write-overlap class; licences bar code reuse.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Superseded in part by Addendum seq 11 (non-commercial licenses permit personal reuse -> P4); Basalt v0.7.1 HC overlap regression retained under P2."
    },
    {
      "seq": 7,
      "stage": 1,
      "ts": "2026-12-08T08:36:13Z",
      "verbatim": "Value: refine epyc-root /research-intake — (i) three framing questions at the head of each Stage 2 dive brief; (ii) allow a second, deeper dive on the top-ranked intake before Literature Expansion on others; (iii) rename the dive-surfaced list to 'parked tangents', not auto-expanded; (iv) cap preliminary actionables at 3 per dive; (v) a 'drop half the directions' check on the Stage 3 plan; (vi) hot-path explanation in dive reports. Treat as proposals for the operator.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Superseded by Addendum seq 12: replaced with the 4 balanced refinements preserving full Literature Expansion breadth under P8; non-expanded 'parked tangents' withdrawn."
    },
    {
      "seq": 8,
      "stage": 1,
      "ts": "2026-12-08T08:36:13Z",
      "verbatim": "Value: deferred training (DF2-FT-1 21-30 MI210-h estimate, DF2-BLOCK16, a FlashHead-style cluster fit); blocked by the 2026-11-24 'no training until kernel parity' ruling and HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO; record as a resource note, not a plan.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Superseded by Addendum seq 10: 2026-11-24 training deferral LIFTED for Colab Ultra 20x jobs -> P9 & P4; local MI210/EPYC training stays deferred and Qwen4 own-harness RL stays blocked under K4."
    },
    {
      "seq": 9,
      "stage": 1,
      "ts": "2026-12-08T08:36:13Z",
      "verbatim": "Value: none unless the article body adds data.",
      "disposition": "declined",
      "plan_ref": null,
      "reason": "SmallTide follow-up (intake-3732 + intake-3634 re-encounter) declined under K5; article body unreadable and local phase-sampler arms closed DROP."
    },
    {
      "seq": 10,
      "stage": 3,
      "ts": "2026-12-08T09:30:16Z",
      "verbatim": "1. TRAINING DEFERRAL LIFTED FOR COLAB (operator decision, 2026-12-08): Google AI Ultra 20x (~180-220 RTX PRO 6000 / G4 GPU-hours or ~110 H100 GPU-hours + $100/month Google Cloud credit); 2026-11-24 ruling lifted for Colab jobs; seed ranked Colab training backlog (DF2-FT-1, DF2-BLOCK16, FlashHead cluster fit, PHOTON learned KV compressor); Qwen4 own-harness RL stays blocked by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp).",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Re-evaluated all 17 training/distillation/drafter items in Wave-4 w4b-colab-training-reeval.md; seeded P9 (4 Colab tasks + P4 PHOTON 27B KV compressor) against ~200 G4-h/mo pool while keeping own-harness RL blocked under K4 and local MI210/EPYC training deferred."
    },
    {
      "seq": 11,
      "stage": 3,
      "ts": "2026-12-08T09:30:16Z",
      "verbatim": "2. PHOTON FAMILY CORRECTION: This project is 100% personal, non-commercial use. The non-commercial licences on Lux/PHOTON-R and PHOTON Rebuilt do NOT restrict this use. Treat both as fully usable, forkable and portable code. Evaluate PHOTON Rebuilt GGUF-to-.photon, Lux CPU-first baseline, and Colab-trained learned KV compressor.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Cloned & audited Lux@797e992c2 and PHOTON-Rebuilt@efd1df053 in Wave-4 w4a (opus); upgraded intake-3715 -> adopt_component and intake-3716 -> adopt_patterns; removed all license-based closures from K3 and added INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1 + COLAB-PHOTON-KV-COMPRESSOR-27B-1 to P4."
    },
    {
      "seq": 12,
      "stage": 3,
      "ts": "2026-12-08T09:30:16Z",
      "verbatim": "3. RESEARCH-DEPTH SKILL: BALANCED REFINEMENT ONLY: Do NOT reduce Literature Expansion, auto-expansion of dive-surfaced sources, or the number of Stage 2 sweeps. Acceptable refinements: (i) 3 framing questions, (ii) additional deeper pass on top 1-2 ranked intakes after normal sweeps, (iii) auto-expanded dive-surfaced sources ranked & labelled 'tangent', (iv) 'half the directions' check on Stage-3 actionables only. Withdrawn: non-expanded 'parked tangents'.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Replaced OP-RESEARCH-INTAKE-DEPTH-REFINEMENTS-1 with the exact 4 balanced refinements preserving full breadth/4-wave auto-expansion, explicitly recording 'parked tangents' and breadth-reducing variants as withdrawn."
    }
  ],
  "outcome_reviews": {
    "D8-01": {
      "required_outcome": "Paired Zen 5 48T and MI210 np={1,4,8} ABBA receipt JSON filed in epyc-inference-research with SHA-256 of both MTP files, k=1..4 acceptance curves, tok/s CIs, and reconciled top-65536 acceptance verdict.",
      "review_status": "preserved",
      "review_basis": "Mapped to P1 / QWEN4-MTP-1207-BENCH-1; exact proposed task package covers this outcome on verified active owner handoffs/active/speculative-decoding.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "QWEN4-MTP-1207-BENCH-1",
          "task_text": "- [ ] **QWEN4-MTP-1207-BENCH-1** [inference] Download ggml-org Qwen4-35B-A3B 1207 MTP Q8_0 (26cf4dec...) alongside the pinned pre-1207 file (665a2bdf..., without overwriting QWEN4-35B-LINEUP-SWAP-PACKAGE-1), measure paired k={1,2,3,4} acceptance and tok/s ABBA on Zen 5 48T and MI210 np={1,4,8}, and reconcile the Zen 5 top-65536 70.13%->66.46% acceptance-log conflict.",
          "acceptance": "Paired Zen 5 48T + MI210 np={1,4,8} ABBA JSON receipt filed with both MTP SHA-256s and reconciled top-65536 acceptance note."
        }
      ]
    },
    "D8-02": {
      "required_outcome": "Experimental qwen4exp.cpp supports mean/attn_mix tap selection with 0 greedy diff on mean default and paired mean vs attn_mix acceptance receipt filed on MI210/Zen 5.",
      "review_status": "preserved",
      "review_basis": "Mapped to P1 / QWEN4-DFLASH-TAP-SOURCE-1; exact proposed task package covers this outcome on verified active owner handoffs/active/speculative-decoding.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "QWEN4-DFLASH-TAP-SOURCE-1",
          "task_text": "- [ ] **QWEN4-DFLASH-TAP-SOURCE-1** [inference] Add a per-draft DFlash2 layer-input tap selector (mean vs attn_mix via GGUF metadata + CLI flag, defaulting to mean so incoai Flash-Next stays byte-identical) in experimental src/models/qwen4exp.cpp, verify single-stream bit-identity, and run a paired mean vs attn_mix acceptance screen before any RadixArk Qwen4 DFlash2 trial.",
          "acceptance": "Mean-default single-stream bit-identity PASS + paired mean vs attn_mix acceptance receipt filed."
        }
      ]
    },
    "D8-03": {
      "required_outcome": "Offline JSON receipt compares top-1/top-k token containment and estimated gather bytes for FlashHead clusters vs top-65536 on saved Qwen4 hidden states with GO/DROP verdict.",
      "review_status": "preserved",
      "review_basis": "Mapped to P1 / QWEN4-FLASHHEAD-OFFLINE-SCREEN-1; exact proposed task package covers this outcome on verified active owner handoffs/active/speculative-decoding.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "QWEN4-FLASHHEAD-OFFLINE-SCREEN-1",
          "task_text": "- [ ] **QWEN4-FLASHHEAD-OFFLINE-SCREEN-1** [non-inference] Run an offline draft-head cluster-containment screen on saved Qwen4 draft hidden states comparing FlashHead clustered vocabulary lookup against top-65536 draft vocab on Zen 5 (keeping verify head exact; no MI210 kernel work until containment and gather-cost math pass).",
          "acceptance": "Offline containment + gather-byte JSON receipt filed with GO/DROP verdict."
        }
      ]
    },
    "D8-04": {
      "required_outcome": "MI210 tensor-placement audit JSON records exact device assignment for all 38 Q2_0 tensors in GSQ-IQ3_XXS and states whether Dec 7 MI210 throughput is confounded by CPU fallback.",
      "review_status": "preserved",
      "review_basis": "Mapped to P2 / HIP-Q2-0-PLACEMENT-AUDIT-1; exact proposed task package covers this outcome on verified active owner handoffs/active/quantization-and-low-bit.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "HIP-Q2-0-PLACEMENT-AUDIT-1",
          "task_text": "- [ ] **HIP-Q2-0-PLACEMENT-AUDIT-1** [inference] Inspect MI210 load logs on champion (184b8c9 / 4db1a4c) for GSQ-IQ3_XXS to confirm whether its 38 Q2_0 tensors (30 ffn_down_exps, 6.59 GiB) fell back to CPU due to absent HIP Q2_0 support, and if confirmed, mark Dec 7 35.13 vs 67.24 t/s MI210 result confounded and scope a HIP Q2_0 kernel follow-on.",
          "acceptance": "Tensor-placement JSON receipt confirms CPU vs GPU placement of all 38 Q2_0 tensors."
        }
      ]
    },
    "D8-05": {
      "required_outcome": "Adversarial overlap + all-NaN unit tests pass on experimental branch and rebase-hygiene note pins #34030 as prerequisite to #33721.",
      "review_status": "preserved",
      "review_basis": "Mapped to P2 / QWEN4-HC-OVERLAP-AND-ALLOC-GUARD-1; exact proposed task package covers this outcome on verified active owner handoffs/active/kernel-champion-and-promotion.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "QWEN4-HC-OVERLAP-AND-ALLOC-GUARD-1",
          "task_text": "- [ ] **QWEN4-HC-OVERLAP-AND-ALLOC-GUARD-1** [non-inference] Add adversarial regression tests covering (a) ggml-alloc HC row-write overlap across 1965/2048/2222/4096/8192-tok ubatch boundaries (Basalt v0.7.1 failure class), (b) all-NaN row sentinel safety on gfx90a asm top-k (AITER e62e1a7), and (c) an explicit rebase guard requiring PR #34030 view-parent reuse before any upstream PR #33721 sync.",
          "acceptance": "Adversarial HC overlap + all-NaN unit tests PASS; #34030->#33721 guard recorded."
        }
      ]
    },
    "D8-06": {
      "required_outcome": "MI210 2,048-tok KLD receipt JSON reports per-horizon (24, 128, 512, 2048 tok) mean/max KLD and recommends whether to raise the minimum KLD gate horizon.",
      "review_status": "preserved",
      "review_basis": "Mapped to P2 / KLD-LONG-HORIZON-2K-DRIFT-GATE-1; exact proposed task package covers this outcome on verified active owner handoffs/active/kernel-champion-and-promotion.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "KLD-LONG-HORIZON-2K-DRIFT-GATE-1",
          "task_text": "- [ ] **KLD-LONG-HORIZON-2K-DRIFT-GATE-1** [inference] Measure paired short (24-128 tok) vs long-horizon (2,048+ tok) mean/max KLD on MI210 Qwen4 Q8_0 vs F16/BF16 reference to verify our KLD gate catches late-context quant accumulation drift (alesha-pro@8ae16c8 reported 0.0033->0.217 KL jump at 2,048 tokens).",
          "acceptance": "MI210 24/128/512/2048-tok KLD curve JSON receipt filed."
        }
      ]
    },
    "D8-07": {
      "required_outcome": "Paired feasibility JSON reports exact greedy agreement (0 diffs), lm_head latency delta, and PLE placement PCIe/DRAM latency on MI210 + Zen 5 with GO/DROP verdict.",
      "review_status": "preserved",
      "review_basis": "Mapped to P2 / QWEN4-LMHEAD-CS-AND-PLE-PROBE-1; exact proposed task package covers this outcome on verified active owner handoffs/active/kernel-champion-and-promotion.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "QWEN4-LMHEAD-CS-AND-PLE-PROBE-1",
          "task_text": "- [ ] **QWEN4-LMHEAD-CS-AND-PLE-PROBE-1** [inference] Run a bounded MI210 + Zen 5 feasibility screen of (a) exact Cauchy-Schwarz row-norm top-k pruning over Qwen4 lm_head (bit-exact greedy vs full matmul) and (b) Qwen4 PLE table placement (VRAM vs pinned host RAM zero-copy over PCIe vs NPS4 DRAM).",
          "acceptance": "Feasibility JSON with 0-diff greedy check and 3-placement PLE timings filed."
        }
      ]
    },
    "D8-08": {
      "required_outcome": "Timing receipt JSON reports idle-gap slowdown ratio and per-layer sync microseconds; closes uncore/sync hypothesis if slowdown <1.05x and sync <15.5 us/layer.",
      "review_status": "preserved",
      "review_basis": "Mapped to P3 / C24-CPUSHARE-IDLE-GAP-AND-SYNC-PROBE-1; exact proposed task package covers this outcome on verified active owner handoffs/active/deepseek-v41-flash-evaluation.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "C24-CPUSHARE-IDLE-GAP-AND-SYNC-PROBE-1",
          "task_text": "- [ ] **C24-CPUSHARE-IDLE-GAP-AND-SYNC-PROBE-1** [inference] Add a CPU idle-gap control and host-device sync-overhead timing break-out to C24-MOE-CACHE-CPUSHARE-SMOKE to test whether GPU-phase idle gaps or sync cost (>15.5 us/layer threshold per KIWI) contribute to the cpu-share slowdown on single-socket EPYC + MI210.",
          "acceptance": "Idle-gap ratio + per-layer sync us JSON receipt filed."
        }
      ]
    },
    "D8-09": {
      "required_outcome": "Offline quantization-error and attention-logit KLD receipt compares plain q4_0/q4_1 vs block-mean-subtracted q4_0/q4_1 with GO/DROP verdict.",
      "review_status": "preserved",
      "review_basis": "Mapped to P4 / KVQ-SEALKV-BLOCK-MEAN-OFFSET-PROBE-1; exact proposed task package covers this outcome on verified active owner handoffs/active/long-context-program.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "KVQ-SEALKV-BLOCK-MEAN-OFFSET-PROBE-1",
          "task_text": "- [ ] **KVQ-SEALKV-BLOCK-MEAN-OFFSET-PROBE-1** [non-inference] Run an offline per-channel across-token block-mean offset subtraction probe on saved Qwen4/27B KV activations prior to q4_0/q4_1 quantization (extending closed NEW-15 without adding SealKV's 128 KiB LUT or CPTC decode kernel).",
          "acceptance": "Offline block-mean offset KLD/error JSON receipt filed with GO/DROP verdict."
        }
      ]
    },
    "D8-10": {
      "required_outcome": "Long-context gate spec includes aggregation accuracy + non-termination rate thresholds and unit-tested scorer hook; post-EA-POOL-SCREEN MEMENTO whole-position comparison pre-registered.",
      "review_status": "preserved",
      "review_basis": "Mapped to P4 / INF59-AGGREGATION-AND-NONTERM-GATE-1; exact proposed task package covers this outcome on verified active owner handoffs/active/long-context-program.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "INF59-AGGREGATION-AND-NONTERM-GATE-1",
          "task_text": "- [ ] **INF59-AGGREGATION-AND-NONTERM-GATE-1** [non-inference] Add a multi-fact aggregation task and unfinished-episode (non-termination) rate metric to the INF-59 / QSA long-context quality gate (per Jet-QSparse failure mode), and pre-register a post-EA-POOL-SCREEN whole-position MEMENTO scorer comparison.",
          "acceptance": "Updated gate spec + unit test for aggregation/non-termination metrics and MEMENTO pre-registration committed."
        }
      ]
    },
    "D8-11": {
      "required_outcome": "MI210 width {4,6,8} paired tok/s + acceptance receipt filed and CAFE-3 controller design updated with prefix-length de-trending and confidence-bound switch guard.",
      "review_status": "preserved",
      "review_basis": "Mapped to P5 / SPEC-WIDTH-468-AND-DETREND-PROBE-1; exact proposed task package covers this outcome on verified active owner handoffs/active/speculative-decoding.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-WIDTH-468-AND-DETREND-PROBE-1",
          "task_text": "- [ ] **SPEC-WIDTH-468-AND-DETREND-PROBE-1** [inference] Run a bounded MI210 verify-width {4, 6, 8} plateau probe anchored on the verified mmvq.cu:727 4->5 MMVQ/MMQ crossover, and incorporate SPIRIT-style prefix-length de-trending plus confidence bounds into the CAFE-3 adaptive width controller spec.",
          "acceptance": "MI210 width {4,6,8} receipt JSON + CAFE-3 de-trending spec update filed."
        }
      ]
    },
    "D8-12": {
      "required_outcome": "Offline replay JSON reports simulated speedup and regret for Splice copy spans and cost-aware UCB vs fixed best arm with GO/DROP gate for server-side per-request drafter switching.",
      "review_status": "preserved",
      "review_basis": "Mapped to P5 / SPEC-SPLICE-AND-BANDIT-OFFLINE-REPLAY-1; exact proposed task package covers this outcome on verified active owner handoffs/active/speculative-decoding.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-SPLICE-AND-BANDIT-OFFLINE-REPLAY-1",
          "task_text": "- [ ] **SPEC-SPLICE-AND-BANDIT-OFFLINE-REPLAY-1** [non-inference] Replay retained frontdoor coding and research traces offline on Zen 5 comparing tuned n-gram/suffix drafters against Splice copy spans and a probe-free cost-aware UCB drafter selector (committed tok/s reward per BanditSpec@4e6dd869) before any server-side per-request speculative.type plumbing.",
          "acceptance": "Offline replay JSON receipt with regret/speedup table and GO/DROP verdict filed."
        }
      ]
    },
    "D8-13": {
      "required_outcome": "Zen 5 CPU parity JSON compares tstt vs parakeet.cpp vs MI210 whisper.cpp on WER, RTF, duration-0 edge cases, and RAM/VRAM footprint with GO/DROP recommendation.",
      "review_status": "preserved",
      "review_basis": "Mapped to P6 / STT-TSTT-PARAKEET-ZEN5-PARITY-1; exact proposed task package covers this outcome on verified active owner handoffs/active/speech-and-multimodal.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "STT-TSTT-PARAKEET-ZEN5-PARITY-1",
          "task_text": "- [ ] **STT-TSTT-PARAKEET-ZEN5-PARITY-1** [non-inference] Evaluate tstt (--quant q8 --fold-ln) with Parakeet-110M on Zen 5 CPU against local parakeet.cpp (verifying both TDT duration-0 loop guards and normalized WER on clean/noisy/long clips) and MI210 whisper.cpp RTF/VRAM offload before considering AVX-512 VNNI kernels or Qwen-Audio-Jev-Tiny VAD.",
          "acceptance": "Zen 5 STT parity JSON receipt with WER/RTF/duration-0 checks filed."
        }
      ]
    },
    "D8-14": {
      "required_outcome": "Pairwise judge harness supports randomized order swap with tie retention and position-consistency reporting; unit test verifies order-flip detection.",
      "review_status": "preserved",
      "review_basis": "Mapped to P6 / EVL14-JUDGE-ORDER-SWAP-AUDIT-1; exact proposed task package covers this outcome on verified active owner handoffs/active/eval-tower-program.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVL14-JUDGE-ORDER-SWAP-AUDIT-1",
          "task_text": "- [ ] **EVL14-JUDGE-ORDER-SWAP-AUDIT-1** [non-inference] Add randomized answer-order A/B swap and tie-retention checks to pairwise LLM/audio judge harnesses under EVL-14 scoring infrastructure (grounded in Qwen-Audio-Jev 15/32 vs 32/32 order-flip evidence).",
          "acceptance": "Order-swap + tie-retention judge helper and unit test PASS."
        }
      ]
    },
    "D8-15": {
      "required_outcome": "Offline routing replay suite computes best-single-model and share-preserving shuffle baselines alongside router Pareto frontier; pytest passes.",
      "review_status": "preserved",
      "review_basis": "Mapped to P7 / RTG09-RM3-POOL-BEST-AND-SHUFFLE-CONTROL-1; exact proposed task package covers this outcome on verified active owner handoffs/active/routing-program.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "RTG09-RM3-POOL-BEST-AND-SHUFFLE-CONTROL-1",
          "task_text": "- [ ] **RTG09-RM3-POOL-BEST-AND-SHUFFLE-CONTROL-1** [non-inference] Add RouteMatrix's training-selected best-single-model and share-preserving shuffle baselines to offline RM-3 Pareto promotion and RC-6a routing replay tests (zero live stack changes).",
          "acceptance": "Offline replay baselines implemented and targeted pytest PASS."
        }
      ]
    },
    "D8-16": {
      "required_outcome": "Skill-bank benchmark harness contract/validator enforces paired no-skill, original, and simple-rewrite arms with held-out split and token-cost logging; unit test passes.",
      "review_status": "preserved",
      "review_basis": "Mapped to P7 / EVL14-SKILL-AB-SIMPLE-REWRITE-CONTROL-1; exact proposed task package covers this outcome on verified active owner handoffs/active/eval-tower-program.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVL14-SKILL-AB-SIMPLE-REWRITE-CONTROL-1",
          "task_text": "- [ ] **EVL14-SKILL-AB-SIMPLE-REWRITE-CONTROL-1** [non-inference] Require paired no-skill, original-skill, and simple-rewrite baselines plus held-out item checks and token-cost accounting in any skill-bank optimization benchmark (per SkillsBench 2612.08318v1).",
          "acceptance": "Paired baseline contract + unit test PASS."
        }
      ]
    },
    "D8-17": {
      "required_outcome": "Operator ruling recorded (KEEP-K1-DECLINE vs BOUNDED-GLP-PROTOTYPE-APPROVED with tool/shell isolation boundary).",
      "review_status": "preserved",
      "review_basis": "Mapped to P8 / OP-ABLITERATION-GLP-K1-EXCEPTION-1; exact proposed task package covers this outcome on verified active owner handoffs/active/speculative-decoding.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "OP-ABLITERATION-GLP-K1-EXCEPTION-1",
          "task_text": "- [ ] **OP-ABLITERATION-GLP-K1-EXCEPTION-1** [operator-decision] Operator decides whether to keep Dec 7 K1 exclusion (declining runtime GLP projection with zero compute) or grant a bounded exception for an isolated, tool-free qwen4exp.cpp post-HC GLP projection prototype (alpha=0 bit-exact 0.000000 KLD, alpha=1 benign KLD + MTP k=2/3 delta + Fool's Gold correctness/degeneracy suite; OBLITERATED weight swap already declined).",
          "acceptance": "Operator ruling recorded in speculative-decoding.md."
        }
      ]
    },
    "D8-18": {
      "required_outcome": "Operator selection recorded for all 4 balanced refinements and approved edits applied to .claude/skills/research-intake/SKILL.md (or declined).",
      "review_status": "preserved",
      "review_basis": "Mapped to P8 / OP-RESEARCH-INTAKE-DEPTH-REFINEMENTS-1; exact proposed task package covers this outcome on verified active owner handoffs/active/reviewer-control-plane.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/reviewer-control-plane.md",
          "task_id": "OP-RESEARCH-INTAKE-DEPTH-REFINEMENTS-1",
          "task_text": "- [ ] **OP-RESEARCH-INTAKE-DEPTH-REFINEMENTS-1** [operator-decision] Operator selects which of the 4 balanced research-depth refinements to adopt into .claude/skills/research-intake/SKILL.md while preserving full Literature Expansion breadth and 4-wave auto-expansion: (i) open every Stage-2 dive brief with 3 framing questions (one idea / its edge / single result that would move it); (ii) run an ADDITIONAL deeper pass on the top 1-2 ranked intakes after normal sweeps (never replacing breadth); (iii) continue auto-expanding dive-surfaced sources but rank and label tangents as 'tangent' so they feed the KB without steering the plan; (iv) apply 'would it say more with half the directions?' only to Stage-3 actionables, never to ingestion/expansion. (Withdrawn: non-expanded 'parked tangents' and any depth-first variant replacing breadth.)",
          "acceptance": "Operator ruling recorded for all 4 balanced refinements."
        }
      ]
    },
    "D8-19": {
      "required_outcome": "Offline Zen 5 screen JSON reports Qwen3.8-27B full-attn KV pooling vs window+landmarks quality/KLD and recall-only control with GO/DROP gate for Colab compressor training.",
      "review_status": "preserved",
      "review_basis": "Mapped to P4 / INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1; exact proposed task package covers this outcome on verified active owner handoffs/active/long-context-program.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1",
          "task_text": "- [ ] **INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1** [non-inference] Adapt Lux@797e992c2 (usable personal non-commercial code) KV pooling math on captured Qwen3.8-27B 16 full-attention layer KV activations (CPU-first offline baseline, gated on reading EA-POOL-SCREEN), plus optional PHOTON-Rebuilt@efd1df053 recall-only vs latent+recall shim comparison to separate retrieval copy-back from KV pooling.",
          "acceptance": "Offline Lux KV pooling + recall-only control JSON receipt filed with GO/DROP verdict."
        }
      ]
    },
    "D8-20": {
      "required_outcome": "Colab-trained qwen-kv-compressor.safetensors archived with SHA-256 and local MI210 + Zen 5 validation receipt reports KLD, LongBench/RULER parity vs full KV, and 32K/256K decode tok/s.",
      "review_status": "preserved",
      "review_basis": "Mapped to P4 / COLAB-PHOTON-KV-COMPRESSOR-27B-1; exact proposed task package covers this outcome on verified active owner handoffs/active/long-context-program.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "COLAB-PHOTON-KV-COMPRESSOR-27B-1",
          "task_text": "- [ ] **COLAB-PHOTON-KV-COMPRESSOR-27B-1** [non-inference] Train a PHOTON-style learned KV compressor (using Lux@797e992c2 trainer math, ~10:1 chunk ratio + local window + landmarks) on Google AI Ultra 20x Colab against frozen Qwen3.8-27B 16 full-attention layers only (estimate: 12-32 G4 GPU-h, 24h checkpoint/resume), returning compact compressor weights (qwen-kv-compressor.safetensors) for local MI210/Zen 5 KLD, LongBench/RULER, and decode tok/s validation via post-prefill cache rewrite (forward-porting per-cell bias from 379bf8695).",
          "acceptance": "Compressor weights SHA-256 + local MI210/Zen 5 KLD, LongBench/RULER, and decode tok/s receipt filed."
        }
      ]
    },
    "D8-21": {
      "required_outcome": "Colab-trained df2-ft1-*-Q8_0.gguf archived with SHA-256 and local MI210 + Zen 5 ABBA receipt confirms acceptance lift and decode tok/s delta with zero KLD regression.",
      "review_status": "preserved",
      "review_basis": "Mapped to P9 / COLAB-DF2-FT1-REALIGN-PILOT-1; exact proposed task package covers this outcome on verified active owner handoffs/active/speculative-decoding.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "COLAB-DF2-FT1-REALIGN-PILOT-1",
          "task_text": "- [ ] **COLAB-DF2-FT1-REALIGN-PILOT-1** [non-inference] Colab Ultra 20x Rank #1: Execute DF2-FT-1 (27B DFlash2 KL re-alignment pilot on served agentic traffic, target frozen; estimate: 8-16 G4 GPU-h pilot / 21-30 GPU-h full + regen, 24h checkpoint/resume), returning df2-ft1-*-Q8_0.gguf drafter weights for local MI210 + Zen 5 validation (KLD <= 0.005, :8083 temp-1 agentic acceptance lift over 0.29-0.39 baseline, paired ABBA decode tok/s).",
          "acceptance": "df2-ft1 GGUF SHA-256 + local MI210/Zen 5 acceptance/tok-s ABBA receipt filed."
        }
      ]
    },
    "D8-22": {
      "required_outcome": "Initial ~1 GPU-h Colab sweep receipt filed with GO/DROP; if GO, df2-block16-Q8_0.gguf SHA-256 + local MI210/Zen 5 paired acceptance and tok/s receipt filed.",
      "review_status": "preserved",
      "review_basis": "Mapped to P9 / COLAB-DF2-BLOCK16-SWEEP-1; exact proposed task package covers this outcome on verified active owner handoffs/active/speculative-decoding.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "COLAB-DF2-BLOCK16-SWEEP-1",
          "task_text": "- [ ] **COLAB-DF2-BLOCK16-SWEEP-1** [non-inference] Colab Ultra 20x Rank #2/#3: Run DF2-BLOCK16 drafter first sweep on Colab Ultra 20x (estimate: ~1 G4 GPU-h initial sweep; 16-32 G4 GPU-h full block-16 run if sweep clears, 24h checkpoint/resume), returning df2-block16-Q8_0.gguf (with explicit dflash.block_size=16) for local MI210 + Zen 5 acceptance, KLD, and paired tok/s validation.",
          "acceptance": "Colab sweep JSON + (if GO) local MI210/Zen 5 block-16 GGUF validation receipt filed."
        }
      ]
    },
    "D8-23": {
      "required_outcome": "Cluster centroid artifact archived with SHA-256 and local Zen 5 + MI210 paired receipt compares FlashHead clusters vs top-65536 and full 248k draft vocab on acceptance and tok/s.",
      "review_status": "preserved",
      "review_basis": "Mapped to P9 / COLAB-FLASHHEAD-QWEN4-CLUSTER-FIT-1; exact proposed task package covers this outcome on verified active owner handoffs/active/speculative-decoding.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "COLAB-FLASHHEAD-QWEN4-CLUSTER-FIT-1",
          "task_text": "- [ ] **COLAB-FLASHHEAD-QWEN4-CLUSTER-FIT-1** [non-inference] Colab Ultra 20x Rank #2: Fit FlashHead-style cluster centroids for the Qwen4-35B-A3B MTP / DFlash2 draft head on Colab Ultra 20x (estimate: 2-6 G4 GPU-h, single session), returning qwen4-mtp-clusters.safetensors for local Zen 5 + MI210 draft acceptance and prefill/decode tok/s validation (verify head kept exact).",
          "acceptance": "Cluster centroid SHA-256 + local Zen 5/MI210 acceptance and tok/s receipt filed."
        }
      ]
    },
    "D8-24": {
      "required_outcome": "Paired DWC vs CD-OPD student Q8_0 GGUF artifacts archived with SHA-256 and local Zen 5 + MI210 KLD, acceptance, and benchmark receipt filed.",
      "review_status": "preserved",
      "review_basis": "Mapped to P9 / COLAB-DISTILL-DWC-CDOPD-PILOT-1; exact proposed task package covers this outcome on verified active owner handoffs/active/speculative-decoding.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "COLAB-DISTILL-DWC-CDOPD-PILOT-1",
          "task_text": "- [ ] **COLAB-DISTILL-DWC-CDOPD-PILOT-1** [non-inference] Colab Ultra 20x Conditional Rank #4/#7: Run a budget-matched Colab distillation pilot comparing DWC restricted-KL (intake-3645, estimate: 8-16 G4 GPU-h) vs CD-OPD causal step selection (intake-3727, estimate: 16-32 G4 GPU-h, noting 56.8% top-1 causal selector precision) on a small drafter/student, returning Q8_0 GGUF artifacts for local Zen 5 + MI210 KLD and acceptance/eval validation after Ranks #1-#3.",
          "acceptance": "DWC vs CD-OPD GGUF SHA-256s + local Zen 5/MI210 validation receipt filed."
        }
      ]
    },
    "D8-25": {
      "required_outcome": "Decline OBLITERATED weight swap (missing 858.6M-param MTP block, GPQA 143->135/198, no enable_thinking).",
      "review_status": "closed-with-basis",
      "review_basis": "Directly disqualified on verified parameter deficit (no MTP) and equal-budget GPQA drop.",
      "task_refs": []
    },
    "D8-26": {
      "required_outcome": "Decline RegLUT, CodeGEMM, Decode Late, SealKV/CPTC decode kernels, and ExLlamaV3 v1.7.1 wave32-only ports on MI210/Zen 5.",
      "review_status": "closed-with-basis",
      "review_basis": "Hardware arithmetic and code verification rule out all five kernel ports on MI210/Zen 5.",
      "task_refs": []
    },
    "D8-27": {
      "required_outcome": "Close Ark, WhiteMatter, and SWAT as knowledge-only (from-scratch pretraining only; PHOTON/Lux/PHOTON-Rebuilt promoted to P4).",
      "review_status": "closed-with-basis",
      "review_basis": "From-scratch pretraining scale exceeds single-GPU monthly Colab pool.",
      "task_refs": []
    },
    "D8-28": {
      "required_outcome": "Keep Qwen4 own-harness RL blocked by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp) and keep local MI210/EPYC training deferred until kernel parity.",
      "review_status": "closed-with-basis",
      "review_basis": "Explicitly preserved NO_GO gate per 2026-12-08 Addendum #1.",
      "task_refs": []
    },
    "D8-29": {
      "required_outcome": "Decline SmallTide phase-temperature re-encounter (no new evidence over closed DROP receipts).",
      "review_status": "closed-with-basis",
      "review_basis": "Zero new evidence over closed DROP receipts.",
      "task_refs": []
    },
    "D8-30": {
      "required_outcome": "Record Self-Govern jury caution, Octopus-SI-OS borrow-only patterns, and requested re-encounters as knowledge-only.",
      "review_status": "closed-with-basis",
      "review_basis": "No distinct immediate engineering gap beyond P7/P8.",
      "task_refs": []
    },
    "D8-31": {
      "required_outcome": "Monitor looped-LM self-speculation (and conditional Colab LoopD/LoopAhead drafters) until a looped checkpoint passes local K0 accuracy parity.",
      "review_status": "closed-with-basis",
      "review_basis": "Unfired backbone-quality trigger.",
      "task_refs": []
    },
    "D8-32": {
      "required_outcome": "Monitor Zen 5 16-row interleaved Q2_0 layout until 2-bit quality gate clears.",
      "review_status": "closed-with-basis",
      "review_basis": "Unfired quality-gate trigger.",
      "task_refs": []
    },
    "D8-33": {
      "required_outcome": "Monitor MFlashKV stream-ordered submit/finish batching until MI210 DRAM-tier KV spill becomes a measured bottleneck.",
      "review_status": "closed-with-basis",
      "review_basis": "Unfired DRAM-tier bottleneck trigger.",
      "task_refs": []
    },
    "D8-34": {
      "required_outcome": "Monitor Qwen4-35B-A3B KV compressor (sparse attn already caps KV reads) and Colab Splice SFT (gated on P5 offline replay).",
      "review_status": "closed-with-basis",
      "review_basis": "Unfired bottleneck / replay triggers per Wave-4 w4a/w4b.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **QWEN4-MTP-1207-BENCH-1** [inference] Download ggml-org Qwen4-35B-A3B 1207 MTP Q8_0 (26cf4dec...) alongside the pinned pre-1207 file (665a2bdf..., without overwriting QWEN4-35B-LINEUP-SWAP-PACKAGE-1), measure paired k={1,2,3,4} acceptance and tok/s ABBA on Zen 5 48T and MI210 np={1,4,8}, and reconcile the Zen 5 top-65536 70.13%->66.46% acceptance-log conflict."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **QWEN4-DFLASH-TAP-SOURCE-1** [inference] Add a per-draft DFlash2 layer-input tap selector (mean vs attn_mix via GGUF metadata + CLI flag, defaulting to mean so incoai Flash-Next stays byte-identical) in experimental src/models/qwen4exp.cpp, verify single-stream bit-identity, and run a paired mean vs attn_mix acceptance screen before any RadixArk Qwen4 DFlash2 trial."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **QWEN4-FLASHHEAD-OFFLINE-SCREEN-1** [non-inference] Run an offline draft-head cluster-containment screen on saved Qwen4 draft hidden states comparing FlashHead clustered vocabulary lookup against top-65536 draft vocab on Zen 5 (keeping verify head exact; no MI210 kernel work until containment and gather-cost math pass)."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **HIP-Q2-0-PLACEMENT-AUDIT-1** [inference] Inspect MI210 load logs on champion (184b8c9 / 4db1a4c) for GSQ-IQ3_XXS to confirm whether its 38 Q2_0 tensors (30 ffn_down_exps, 6.59 GiB) fell back to CPU due to absent HIP Q2_0 support, and if confirmed, mark Dec 7 35.13 vs 67.24 t/s MI210 result confounded and scope a HIP Q2_0 kernel follow-on."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **QWEN4-HC-OVERLAP-AND-ALLOC-GUARD-1** [non-inference] Add adversarial regression tests covering (a) ggml-alloc HC row-write overlap across 1965/2048/2222/4096/8192-tok ubatch boundaries (Basalt v0.7.1 failure class), (b) all-NaN row sentinel safety on gfx90a asm top-k (AITER e62e1a7), and (c) an explicit rebase guard requiring PR #34030 view-parent reuse before any upstream PR #33721 sync."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **KLD-LONG-HORIZON-2K-DRIFT-GATE-1** [inference] Measure paired short (24-128 tok) vs long-horizon (2,048+ tok) mean/max KLD on MI210 Qwen4 Q8_0 vs F16/BF16 reference to verify our KLD gate catches late-context quant accumulation drift (alesha-pro@8ae16c8 reported 0.0033->0.217 KL jump at 2,048 tokens)."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **QWEN4-LMHEAD-CS-AND-PLE-PROBE-1** [inference] Run a bounded MI210 + Zen 5 feasibility screen of (a) exact Cauchy-Schwarz row-norm top-k pruning over Qwen4 lm_head (bit-exact greedy vs full matmul) and (b) Qwen4 PLE table placement (VRAM vs pinned host RAM zero-copy over PCIe vs NPS4 DRAM)."
    },
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **C24-CPUSHARE-IDLE-GAP-AND-SYNC-PROBE-1** [inference] Add a CPU idle-gap control and host-device sync-overhead timing break-out to C24-MOE-CACHE-CPUSHARE-SMOKE to test whether GPU-phase idle gaps or sync cost (>15.5 us/layer threshold per KIWI) contribute to the cpu-share slowdown on single-socket EPYC + MI210."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **KVQ-SEALKV-BLOCK-MEAN-OFFSET-PROBE-1** [non-inference] Run an offline per-channel across-token block-mean offset subtraction probe on saved Qwen4/27B KV activations prior to q4_0/q4_1 quantization (extending closed NEW-15 without adding SealKV's 128 KiB LUT or CPTC decode kernel)."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **INF59-AGGREGATION-AND-NONTERM-GATE-1** [non-inference] Add a multi-fact aggregation task and unfinished-episode (non-termination) rate metric to the INF-59 / QSA long-context quality gate (per Jet-QSparse failure mode), and pre-register a post-EA-POOL-SCREEN whole-position MEMENTO scorer comparison."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-WIDTH-468-AND-DETREND-PROBE-1** [inference] Run a bounded MI210 verify-width {4, 6, 8} plateau probe anchored on the verified mmvq.cu:727 4->5 MMVQ/MMQ crossover, and incorporate SPIRIT-style prefix-length de-trending plus confidence bounds into the CAFE-3 adaptive width controller spec."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-SPLICE-AND-BANDIT-OFFLINE-REPLAY-1** [non-inference] Replay retained frontdoor coding and research traces offline on Zen 5 comparing tuned n-gram/suffix drafters against Splice copy spans and a probe-free cost-aware UCB drafter selector (committed tok/s reward per BanditSpec@4e6dd869) before any server-side per-request speculative.type plumbing."
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **STT-TSTT-PARAKEET-ZEN5-PARITY-1** [non-inference] Evaluate tstt (--quant q8 --fold-ln) with Parakeet-110M on Zen 5 CPU against local parakeet.cpp (verifying both TDT duration-0 loop guards and normalized WER on clean/noisy/long clips) and MI210 whisper.cpp RTF/VRAM offload before considering AVX-512 VNNI kernels or Qwen-Audio-Jev-Tiny VAD."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EVL14-JUDGE-ORDER-SWAP-AUDIT-1** [non-inference] Add randomized answer-order A/B swap and tie-retention checks to pairwise LLM/audio judge harnesses under EVL-14 scoring infrastructure (grounded in Qwen-Audio-Jev 15/32 vs 32/32 order-flip evidence)."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **RTG09-RM3-POOL-BEST-AND-SHUFFLE-CONTROL-1** [non-inference] Add RouteMatrix's training-selected best-single-model and share-preserving shuffle baselines to offline RM-3 Pareto promotion and RC-6a routing replay tests (zero live stack changes)."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EVL14-SKILL-AB-SIMPLE-REWRITE-CONTROL-1** [non-inference] Require paired no-skill, original-skill, and simple-rewrite baselines plus held-out item checks and token-cost accounting in any skill-bank optimization benchmark (per SkillsBench 2612.08318v1)."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **OP-ABLITERATION-GLP-K1-EXCEPTION-1** [operator-decision] Operator decides whether to keep Dec 7 K1 exclusion (declining runtime GLP projection with zero compute) or grant a bounded exception for an isolated, tool-free qwen4exp.cpp post-HC GLP projection prototype (alpha=0 bit-exact 0.000000 KLD, alpha=1 benign KLD + MTP k=2/3 delta + Fool's Gold correctness/degeneracy suite; OBLITERATED weight swap already declined)."
    },
    {
      "owner": "handoffs/active/reviewer-control-plane.md",
      "task_text": "- [ ] **OP-RESEARCH-INTAKE-DEPTH-REFINEMENTS-1** [operator-decision] Operator selects which of the 4 balanced research-depth refinements to adopt into .claude/skills/research-intake/SKILL.md while preserving full Literature Expansion breadth and 4-wave auto-expansion: (i) open every Stage-2 dive brief with 3 framing questions (one idea / its edge / single result that would move it); (ii) run an ADDITIONAL deeper pass on the top 1-2 ranked intakes after normal sweeps (never replacing breadth); (iii) continue auto-expanding dive-surfaced sources but rank and label tangents as 'tangent' so they feed the KB without steering the plan; (iv) apply 'would it say more with half the directions?' only to Stage-3 actionables, never to ingestion/expansion. (Withdrawn: non-expanded 'parked tangents' and any depth-first variant replacing breadth.)"
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1** [non-inference] Adapt Lux@797e992c2 (usable personal non-commercial code) KV pooling math on captured Qwen3.8-27B 16 full-attention layer KV activations (CPU-first offline baseline, gated on reading EA-POOL-SCREEN), plus optional PHOTON-Rebuilt@efd1df053 recall-only vs latent+recall shim comparison to separate retrieval copy-back from KV pooling."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **COLAB-PHOTON-KV-COMPRESSOR-27B-1** [non-inference] Train a PHOTON-style learned KV compressor (using Lux@797e992c2 trainer math, ~10:1 chunk ratio + local window + landmarks) on Google AI Ultra 20x Colab against frozen Qwen3.8-27B 16 full-attention layers only (estimate: 12-32 G4 GPU-h, 24h checkpoint/resume), returning compact compressor weights (qwen-kv-compressor.safetensors) for local MI210/Zen 5 KLD, LongBench/RULER, and decode tok/s validation via post-prefill cache rewrite (forward-porting per-cell bias from 379bf8695)."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **COLAB-DF2-FT1-REALIGN-PILOT-1** [non-inference] Colab Ultra 20x Rank #1: Execute DF2-FT-1 (27B DFlash2 KL re-alignment pilot on served agentic traffic, target frozen; estimate: 8-16 G4 GPU-h pilot / 21-30 GPU-h full + regen, 24h checkpoint/resume), returning df2-ft1-*-Q8_0.gguf drafter weights for local MI210 + Zen 5 validation (KLD <= 0.005, :8083 temp-1 agentic acceptance lift over 0.29-0.39 baseline, paired ABBA decode tok/s)."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **COLAB-DF2-BLOCK16-SWEEP-1** [non-inference] Colab Ultra 20x Rank #2/#3: Run DF2-BLOCK16 drafter first sweep on Colab Ultra 20x (estimate: ~1 G4 GPU-h initial sweep; 16-32 G4 GPU-h full block-16 run if sweep clears, 24h checkpoint/resume), returning df2-block16-Q8_0.gguf (with explicit dflash.block_size=16) for local MI210 + Zen 5 acceptance, KLD, and paired tok/s validation."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **COLAB-FLASHHEAD-QWEN4-CLUSTER-FIT-1** [non-inference] Colab Ultra 20x Rank #2: Fit FlashHead-style cluster centroids for the Qwen4-35B-A3B MTP / DFlash2 draft head on Colab Ultra 20x (estimate: 2-6 G4 GPU-h, single session), returning qwen4-mtp-clusters.safetensors for local Zen 5 + MI210 draft acceptance and prefill/decode tok/s validation (verify head kept exact)."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **COLAB-DISTILL-DWC-CDOPD-PILOT-1** [non-inference] Colab Ultra 20x Conditional Rank #4/#7: Run a budget-matched Colab distillation pilot comparing DWC restricted-KL (intake-3645, estimate: 8-16 G4 GPU-h) vs CD-OPD causal step selection (intake-3727, estimate: 16-32 G4 GPU-h, noting 56.8% top-1 causal selector precision) on a small drafter/student, returning Q8_0 GGUF artifacts for local Zen 5 + MI210 KLD and acceptance/eval validation after Ranks #1-#3."
    }
  ]
}
```
