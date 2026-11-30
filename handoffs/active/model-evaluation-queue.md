# Model Evaluation Queue

> **Fold destination** (BRF-T7-F8, BRF-T7-1, route 1b, 2026-11-03): every former handoff of this plan target is a `## Track:` with its own gate marker: `model-evaluation-queue`, `gpu-candidates-surface-qwen38-update`, `paw-compiled-specialists` (rows INF-61, INF-76 retired into EVL-02). The former `model-evaluation-queue.md` body is `## Track: model-evaluation-queue`; tracks those handoffs already had are lifted verbatim after their owner.

**Status**: ACTIVE — the model-evaluation queue (backlog refactor 2026-11, BRF-T1-MEQ, operator D2): every candidate-model trial, bake-off and new-quant trial. Route 1a keeps it as 3 gate-homogeneous files; they merge into this file at BRF-T7-MEQ once per-track gates (route 1b) carry the gated groups.
**Row**: EVL-02
**Domain**: research-evaluation
**Created**: 2026-11-02 (anchor: the former `architect-model-selection-bench.md`, row EVL-02)
**Parent index**: [research-evaluation-index.md](research-evaluation-index.md)

> Queue files: this one (ungated group, row EVL-02) · [gpu-candidates-surface-qwen38-update.md](model-evaluation-queue.md#track-gpu-candidates-surface-qwen38-update) (gated on INF-60, row INF-61) · [paw-compiled-specialists.md](model-evaluation-queue.md#track-paw-compiled-specialists) (gated on EVL-08, row INF-76).
> The part below down to the first `## Track:` is the former architect-model-selection-bench handoff; it inherits the
> row's Deps. Each `## Track:` section is a folded handoff; its `<!-- gate: -->` marker reproduces the former row's Deps.

**Priority**: MEDIUM — T6 inference-ready (rank 36), 112 open across 30 candidate-model tracks, only 4 blocked; routine bake-off queue that fills compute gaps.

> **2026-11-29 MEMORY-BANDWIDTH ERA FENCE (POST-REBOOT VERIFIED):** Host memory subsystem restored to **12×96 GB DDR5-5600 MT/s + DF channel interleaving ON** (live `scripts/session/preflight_membw.sh`: **1-NUMA 24T = 117.8–124.8 GB/s** [was 36.3], **48T half = 248.8 GB/s**, **96T local = 539.3 GB/s / `--interleave=all` = 485.9 GB/s** [was 155.4]). All pre-2026-11-29 CPU bandwidth, decode-roofline, and NUMA/`--interleave=all` timings are **INVALID for cross-era comparison** — re-baseline under `scripts/session/preflight_membw.sh` (`hsmp.py` retired; do NOT reopen DF-interleave/APBDIS/FCLK; monitor host DIMMA~F vs 85°C alarm).

> **2026-11-29 Compaction Note:** Closed checkboxes (`134`) and historical prose/tracks were archived verbatim to [`../archived/2026-11-pre-reset/model-evaluation-queue.md`](../archived/2026-11-pre-reset/model-evaluation-queue.md). All active open boxes below are preserved intact (including multi-line wrapped text).

## Track: model-evaluation-queue
- [ ] **Phase 1** — current arms (Qwen3.8-27B, Qwen3.8-Flash-Next, Qwen3.6-35B-A3B-MTP-Q8_0) × {AIME'25, GPQA-Diamond, MMLU-Pro control}, paired, seed-pinned, MEASUREMENT-stamped. (re-scoped 2026-11-03 from A1 Qwen3.5-122B IQ2_M, A2 122B Q4_K_M and A3 Qwen3.6-27B Q8: deleted; arms now Qwen3.8-27B, Qwen3.8-Flash-Next and Qwen3.6-35B-A3B-MTP-Q8_0; only the gpqa_diamond_cot child stays open)
  - [ ] GPU arms (Qwen3.8-27B, Qwen3.8-Flash-Next, Qwen3.6-35B-A3B) × **`gpqa_diamond_cot`** full n=198 — *primary* CoT measure (deferred behind OlympiadBench; n=50 slice done in R2) (re-scoped 2026-11-03 from A1 Qwen3.5-122B IQ2_M and A3 Qwen3.6-27B Q8: deleted; arms now Qwen3.8-27B, Qwen3.8-Flash-Next, Qwen3.6-35B-A3B)
    Driver custody fix (2026-11-19, minddr owner): `scripts/benchmark/gpqa_current_arm.py` now starts each native request runner in an owned session and cleans its process group on success, nonzero exit and cutoff, including after leader exit. Four real fork-based regressions prove a SIGTERM-resistant descendant dies by SIGKILL and is reaped; focused suite **37 passed**. Existing prepared driver copies and source seals are unchanged and must be refreshed before publishing this version. No smoke PASS or model verdict follows; full three-arm box stays open. [no-belief: implementation and offline process-custody tests]
    27B custody refresh (2026-11-19): refreshed prepared driver from root commit `681d1e9744e75e78a4c20540ac3bb40e7865020a`, SHA256 `99a56509e90adc17e18aaaae952f9eafa1e3f59bfef8f4ac305aecfb61143313`, and updated its config source seal. Prepared validation accepted 198 pinned items; republish rc0, **GPU busy / native smoke queued, NOT PASS or ready**. Updated exact-file pins in `docs/reports/model-evaluation/gpqa-q38-27b-20261119.json`; full198 box remains open. [no-belief: row preparation and publication only]
    Current-arm execution contract (2026-11-19): v10 production-store build 10303; Qwen3.8-27B Q8_0 + DFlash2 cap7 first, then Flash-Next UD-IQ4_XS and 35B-A3B MTP Q8_0 with separately pinned recipes. Metric: full198 accuracy (higher better), parse failures and truncation reported alongside; descriptive current-cohort results, no historical-arm transfer or early winner. Stop-on-answer after exactly 198 validated unique IDs per arm; stop-on-futility at invalid inputs, server/context/device/capture failure; STOP/deadline preserves partial/unknown and returns75. Seed42, sampler0.6/0.95/20, output8192, np1/context32768 for the 27B; est36000s, MI210, resumable per item. The 27B row `meq-gpqa-q38-27b-cot-20261119` was published with native GPU smoke queued (GPU busy; not PASS); pins and protocol: `docs/reports/model-evaluation/gpqa-q38-27b-20261119.json`. It does not close this three-arm box.
    Flash-Next hybrid arm (2026-11-19): `meq-gpqa-flash-next-cot-20261119`, all three UD-IQ4_XS shards + external shared-Q8_0 MTP content-verified before publication; new target -ngl24 (includes output)/draft -ngld99, cap4/pmin0.5, f16KV, np1/context32768/output8192, same pinned198/seed42/sampler. Runtime requires CPU+ROCm target model buffers and active-slot HIP/KFD/VRAM evidence; 33 offline driver tests pass. Publication queued native smoke because GPU busy; NOT PASS and NOT ready. Protocol and existing-file hashes: `docs/reports/model-evaluation/gpqa-flash-next-20261119.json`. No full198 score, optimal-placement claim or production change; this three-arm box remains open.
    Flash-Next custody refresh (2026-11-19): prepared driver now matches root commit `681d1e9744e75e78a4c20540ac3bb40e7865020a`, SHA256 `99a56509e90adc17e18aaaae952f9eafa1e3f59bfef8f4ac305aecfb61143313`; config source seal updated, 198 pinned inputs validated. Republish rc0: **GPU busy / native smoke queued, NOT PASS or ready**. Updated exact-file pins in `docs/reports/model-evaluation/gpqa-flash-next-20261119.json`; full198 box remains open. [no-belief: row preparation and publication only]
    35B-A3B arm (2026-11-19): `meq-gpqa-q36-35b-cot-20261119`, current MTP-Q8_0 content verified against registry SHA256 c1283d8b...a76131 (37801097504 bytes); same-file native MTP cap4 per current registry, target99/f16KV, np1/context32768/output8192, pinned198/seed42/sampler as above. Prepared input-contract validation passes. Publication queued native smoke because GPU busy; NOT PASS and NOT ready. Protocol and existing-file hashes: `docs/reports/model-evaluation/gpqa-q36-35b-20261119.json`. No full198 score, driver change, CPU speed transfer or production change; three-arm box remains open.
    35B-A3B custody refresh (2026-11-19): driver now matches root commit `681d1e9744e75e78a4c20540ac3bb40e7865020a`, SHA256 `99a56509e90adc17e18aaaae952f9eafa1e3f59bfef8f4ac305aecfb61143313`. Repaired retired-worktree source pin to the identical shared-repo file (SHA256 `341b93e027894b861f374f9cdce642dad743fda467b42be25e1f230b4cfc58ec`); prepared validation then accepted 198 inputs. Republish rc0: **GPU busy / native smoke queued, NOT PASS or ready**. Exact-file pins: `docs/reports/model-evaluation/gpqa-q36-35b-20261119.json`; full198 box remains open. [no-belief: row preparation and publication only]
- [ ] **Phase 2 depth probe** — tool-using *planning* (multi-step, stateful) on Qwen3.8-27B (architect_critic) and Qwen3.8-Flash-Next (architect_general).
      The 9-question compliance screen above is a breadth instrument and does not answer it. (re-scoped 2026-11-03 from surviving arms Qwen3.6-27B (A3) / 122B: deleted; now Qwen3.8-27B (architect_critic) and Qwen3.8-Flash-Next (architect_general))
  - 2026-11-19 software result: `scripts/experiments/planning_depth/episode.py` implements bounded sequential tool episodes with synchronous native request/reply capture before execution, exact string-argument validation, unique call IDs, environment-state scoring and explicit UNKNOWN on transport/protocol/deadline/token/turn failures. Existing CF-3c order-service controls exercise inspect→release→final-answer, false success assertions, repair, partial usage and custody of capture; 21 tests pass. No model was evaluated and the parent remains open. Producer registered as `VB-PLANNING-DEPTH-WIRE`; next pin prospective paired cases and arm custody, supply owned endpoint transport/capture, and publish through rowflow. [no-belief: tested implementation only; no model measurement]
  - 2026-11-19 transport/capture software result: `scripts/experiments/planning_depth/native.py` supplies literal-loopback native HTTP with an absolute socket deadline, bounded response bytes, retained native status/headers/body, and exclusive fsynced per-episode JSONL carrying custody and sequence. Capture failures are fatal rather than model UNKNOWN. The episode loop now subtracts request-capture time before invoking HTTP. Focused loop/transport suite: **42 passed**, including stalled headers/body, truncation, redirects, byte bounds, fsync failures and end-to-end journal/episode controls. Native source SHA-256 `f786c415ab231a61b9cf9560e5ee8dfae397e6817ed92fc1971b146206882d4f`. No model measurement or endpoint-ownership claim; parent remains open. Next: pin prospective paired cases and arm custody, integrate a row-owned endpoint launcher with these callbacks, then publish through rowflow. [no-belief: implementation and local HTTP synthetic controls only]
- [ ] **EVL-EVALPERF — Run EvalPerf against our local endpoint** — lowest friction in the cluster: Apache-2.0, native `--backend openai --base-url`, ~15 min/model, ~100 MB. Its measurand is retired instructions via hardware counters, max CV 0.4% across four test beds. **Valid for generated-code scoring only** — instruction counting is explicitly invalid for our bandwidth-bound inference kernels, and was falsified in-session where a tiled traversal executing +1.9% instructions ran **2.83× faster** If EvalPerf separates the coder and architect arms, add EffiBench-X (Python-only, the 308 dated problems, Apache-2.0) as the second efficiency instrument; otherwise record that code-efficiency is not a discriminating axis today.
  - 2026-11-19 shared-task scoring fix: the runner now retains validated per-task normalized DPS and emits a comparison on the exact intersection of coder/architect correct-profiled tasks. Fewer than 30 common tasks is INCONCLUSIVE even if each arm separately profiles at least 30; zero scores remain valid. Focused regression suite: 60 passed, including disjoint and 29/30-overlap cohorts and exclusion of unshared scores. This is an implementation result, not a model verdict. The already-running smoke uses its immutable prior runner blob; do not mutate its inputs. At result filing, apply the declared common-task rule to retained native files; refresh the prepared runner pin only at the next publication boundary. [no-belief: implementation and synthetic regression fixtures; no model measurement]
  - 2026-11-19 continuation: `scripts/experiments/evalperf_endpoint.py` now owns and cleans the native process group on SIGTERM/SIGINT, timeout, nonzero exit and success; cancellation during spawn is deferred until its PID is captured. Direct child is reaped and surviving workers receive SIGKILL. Regression suite: 39 passed, including real cancellation/deadline paths and retention of the first validated arm checkpoint after second-arm failure. This is a code result only; no inference row or model verdict. Next: prepare self-owned endpoints, pinned datasets/environment and native-profiler preflight, register the producer before measurement, then publish through rowflow.
  - 2026-11-19 endpoint custody code result: optional per-arm `launch` starts sequential owned servers, rejects occupied loopback ports and changed prepared stat identities, records command/library/input/PID custody, bounds startup, and reaps each process group on success/failure/timeout/cancellation. Shared process ownership also covers cancellation while the native child and server are both live. Focused suite: 48 passed; no model evaluation or row smoke PASS claimed. Scratch environment `/mnt/raid0/llm/tmp/ernie-image-turbo-evaluation/evalperf/venv` passes upstream `simple_test_profiler()` after pinning Cirron 0.4 with setuptools 80.10.2; package inventory in sibling `environment.txt`. This opens counters only, not a generated-code measurement. Next: cache/pin all datasets, verify model/build identities once and capture stat tuples, configure owned launch arguments and native first-sample smoke predicate, register producer, then publish the bounded two-arm row. [no-belief: implementation and environment preparation; no model measurement]
  - Prospective first row `evalperf-twoarm-cpu-20261119`: model proxies Qwen3.8-27B Q8_0 (coder) and Qwen3.8-Flash-Next UD-IQ4_XS (architect), production v10 CPU build `ffc1bac82`; sequential owned CPU endpoints, thinking disabled on both, no speculative decoding, 4096 output-token cap. This isolates generated-code scoring and does not reproduce production serving recipes. EvalPlus source `26d6d00bb1fd0fa37f39c99d5290da67891d1c5e`, EvalPerf dataset revision `ba4395260c2705af25e3b0ef5b0f69d83a541b1a`, all 118 tasks, one sample/task/arm, temperature 1.0, min_correct=1, one profiler worker. Stop-on-answer after two complete native cohorts; stop-on-futility on changed prepared inputs, failed endpoint/native execution, deadline (14400 seconds/arm), or STOP/cancellation. First-sample smoke proves readiness only. Report correctness over all 118 samples/arm; efficiency only over correct/profiled samples, higher native normalized DPS is better. Compare conditional harmonic scores only on at least 30 common profiled tasks; otherwise inconclusive. One sample cannot establish sampling uncertainty, statistical separation, instrument adoption or a role change; retain every native partial and unknown. Full SHA-256 verification and stat tuples are prepared outside the row in `/mnt/raid0/llm/tmp/ernie-image-turbo-evaluation/evalperf/job/inputs.json`. [no-belief: prospective bounded pilot specification]
- [ ] **INK2-PORT-1** [non-inference, code] Forward-port Inkling 2 Mini (text-only) onto a fresh `llama.cpp-experimental` branch from the current champion: #32217 base inkling2 + #32694 + #32704 + #32752 + #32799, one feature per commit with its test (arch load, 48-slot hybrid memory, 3-pass scaled-expert fixture, inkling2 vocab test). Generic CPU FA only; no HIP FA, iqk or DSpark work in this box. Watch the `n_layer_all` collision with the LiLiCorr head layers and our `llama-graph.h` hybrid inputs. Estimate 6.5-9.5 agent-days. Take a build region claim and never compile on held quarters.
      · constraint: production stays frozen; experimental branch only. Deferred by operator 2026-11-22 until after the v11 promotion; partial work on llama.cpp-experimental-inkling2-20261122@3d01b5e50
      · class: non-inference
      · done when: experimental branch builds CPU-only, loads `ggml-org/Inkling-2-Mini-GGUF:IQ4_NL`, passes the port tests, and its PPL on a short wikitext chunk lands near upstream's 7.69 +/- 0.43 (#32704)
      · gate: none
    - [ ] **INK2-PORT-1a** [non-inference, code] Port #32217 base `inkling2` arch plus missing infra. Model: Inkling 2 Mini (IQ4_NL / Q8_0). Build/base: `llama.cpp-experimental-inkling2-20261122` (partial @ 3d01b5e50: SITU activation + attn_res.block_size done), forked from champion C18 `74c18e2d8`. Includes the relative-position graph input class (`llm_graph_input_mem_hybrid_iswa_rel`) with its `build_attn` rel_pos overload, a conv-state store helper using the no-rollback path, and the `post_arch_tensors` hook in `llama-model.{h,cpp}`; watch `llama-graph.h` hybrid inputs and the `n_layer_all` collision with LiLiCorr head layers. Text-only (skip clip projector). Effort: uncertainty-weighted share of the 6.5-9.5 agent-day core; largest row (est. 2-3 days). starts after v11 promotion (operator 2026-11-22). Take a build region claim; never compile on held quarters; CPU-only builds; one feature per commit with its test.
          · constraint: experimental branch only
          · class: non-inference
          · done when: branch builds CPU-only and the arch-load test loads `ggml-org/Inkling-2-Mini-GGUF:IQ4_NL` without error
          · gate: none
    - [ ] **INK2-PORT-1b** [non-inference, code] Port #32429 attention-mask fixes (prerequisite of #32694). Model: Inkling 2 Mini (IQ4_NL / Q8_0). Build/base: `llama.cpp-experimental-inkling2-20261122` (partial @ 3d01b5e50: SITU activation + attn_res.block_size done), forked from champion C18 `74c18e2d8`. Land before INK2-PORT-1c. Effort: 0.25-0.5 day. starts after v11 promotion (operator 2026-11-22). Take a build region claim; never compile on held quarters; CPU-only builds; one feature per commit with its test.
          · class: non-inference
          · done when: mask fix commit builds and its mask test passes on the fixture
          · gate: INK2-PORT-1a
    - [ ] **INK2-PORT-1c** [non-inference, code] Port #32694 loop arch (`inkling2-loop.cpp`, 48-slot memory filter attn+recr, `llama-quant.cpp`, `models.h`). Model: Inkling 2 Mini (IQ4_NL / Q8_0). Build/base: `llama.cpp-experimental-inkling2-20261122` (partial @ 3d01b5e50: SITU activation + attn_res.block_size done), forked from champion C18 `74c18e2d8`. 48-slot expansion must not collide with `n_layer_all` use at `llama-model.h:355`. Effort: 1.5-2 days. starts after v11 promotion (operator 2026-11-22). Take a build region claim; never compile on held quarters; CPU-only builds; one feature per commit with its test.
          · class: non-inference
          · done when: 48-slot hybrid-memory test passes and model loads with 8 full + 40 SWA@1024 visit caches
          · gate: INK2-PORT-1b
    - [ ] **INK2-PORT-1d** [non-inference, code] Port #32704 scale-pass re-share via the `post_arch_tensors` hook. Model: Inkling 2 Mini (IQ4_NL / Q8_0). Build/base: `llama.cpp-experimental-inkling2-20261122` (partial @ 3d01b5e50: SITU activation + attn_res.block_size done), forked from champion C18 `74c18e2d8`. Add the 3-pass scaled-expert fixture. Effort: 0.25 day (+ fixture). starts after v11 promotion (operator 2026-11-22). Take a build region claim; never compile on held quarters; CPU-only builds; one feature per commit with its test.
          · class: non-inference
          · done when: 3-pass scaled-expert fixture passes; short wikitext PPL lands near upstream 7.69 +/- 0.43
          · gate: INK2-PORT-1c
    - [ ] **INK2-PORT-1e** [non-inference, code] Port only the Inkling hunk of #32752 (chunked rel mask in `llama-graph.cpp` build_attn rel path). Model: Inkling 2 Mini (IQ4_NL / Q8_0). Build/base: `llama.cpp-experimental-inkling2-20261122` (partial @ 3d01b5e50: SITU activation + attn_res.block_size done), forked from champion C18 `74c18e2d8`. Use champion C18's `ggml_mul_mat_set_prec` instead of #32669; skip the rest of #32752. Effort: 0.5-1 day. starts after v11 promotion (operator 2026-11-22). Take a build region claim; never compile on held quarters; CPU-only builds; one feature per commit with its test.
          · class: non-inference
          · done when: chunked-mask path bounds the rel-mask buffer and PPL is unchanged vs INK2-PORT-1d
          · gate: INK2-PORT-1d
    - [ ] **INK2-PORT-1f** [non-inference, code] Port #32799 `ignore_merges` (1 line in `llama-vocab.cpp`) with paired inkling2 vocab tests. Model: Inkling 2 Mini (IQ4_NL / Q8_0). Build/base: `llama.cpp-experimental-inkling2-20261122` (partial @ 3d01b5e50: SITU activation + attn_res.block_size done), forked from champion C18 `74c18e2d8`.  Effort: 0.25 day. starts after v11 promotion (operator 2026-11-22). Take a build region claim; never compile on held quarters; CPU-only builds; one feature per commit with its test.
          · class: non-inference
          · done when: inkling2 vocab test passes; INK2-PORT-1 parent done-when (CPU build, IQ4_NL loads, PPL ~7.69) then satisfied
          · gate: INK2-PORT-1e
- [ ] **INK2-MEAS-1** [inference, CPU] First measurement row, after INK2-PORT-1 (starts after v11 promotion, operator 2026-11-22): CPU quarter (q0-q2, not 88-95), `Inkling-2-Mini IQ4_NL` vs served `Qwen3.6-35B-A3B-MTP-Q8_0` on the same quarter. Question: does Mini decode within 25% of its ~31-40 tok/s bandwidth ceiling, and does it match or beat A3B on our own task set? Arms: tg128 at d=0 and d=8192, 3 interleaved pairs per arm; quality = the existing A3B worker/frontdoor task set (same template, `enable_thinking` matched, MTP off on both arms for the speed number and A3B MTP on as a served reference). Stop-on-answer after 3 pairs; futility if PPL sanity fails or output is degenerate (repetition loops the card warns about). Book need from measured rate + 25%.
      · class: inference
      · done when: tok/s table (labelled) + per-task pass/fail vs A3B filed here, with a GO/NO-GO for INK2-PORT-2 (HIP FA re-homed to src[8]/src[9], DSpark drafter)
      · gate: INK2-PORT-1, INK2-PORT-1a, INK2-PORT-1b, INK2-PORT-1c, INK2-PORT-1d, INK2-PORT-1e, INK2-PORT-1f
- [ ] **INK2-PORT-2a** [non-inference, code] HIP FA via #32740 (indexed bias), inputs re-homed to `src[8]`/`src[9]` (fits GGML_MAX_SRC 10) to avoid our qsa `src[5]`/`src[6]`. Model: Inkling 2 Mini (IQ4_NL / Q8_0). Build/base: `llama.cpp-experimental-inkling2-20261122` (partial @ 3d01b5e50), forked from champion C18 `74c18e2d8`. Op_param 5 flag; bias forces ncols2=1, never MFMA; vec instantiation as a template bit (VGPR gate); touches `fattn.cu`, `fattn-tile.cuh`, `fattn-vec.cuh`, `fattn-common.cuh`, `ggml.c`. Effort: 3-5 days. starts after v11 promotion (operator 2026-11-22); gated follow-up (becomes runnable when its gate closes). Take a build region claim; never compile on held quarters.
      · NEEDS-OWNER: dispatch only on INK2-MEAS-1 GO; ID gates cannot express the verdict condition.
      · class: non-inference
      · done when: HIP build runs Inkling through FA (not the non-FA softmax fallback), residency proved (non-zero VRAM sampled during the run, verify_ggml_linkage.sh), output matches CPU within tolerance
      · gate: INK2-MEAS-1
- [ ] **INK2-PORT-2b** [non-inference, code] iqk CPU per-head-mask FA path (`ops.cpp:10397` gate refusing mask `ne[2] != 1`; per-head mask stride in `iqk/fa`). Model: Inkling 2 Mini (IQ4_NL / Q8_0). Build/base: `llama.cpp-experimental-inkling2-20261122` (partial @ 3d01b5e50), forked from champion C18 `74c18e2d8`. Only if INK2-MEAS-1 shows mask/FA time > 10% of decode; sinks gate stays. Effort: 2-3 days. starts after v11 promotion (operator 2026-11-22); gated follow-up (becomes runnable when its gate closes). Take a build region claim; never compile on held quarters.
      · NEEDS-OWNER: dispatch only on INK2-MEAS-1 GO and mask/FA time above 10%; ID gates cannot express these conditions.
      · class: non-inference
      · done when: iqk FA accepts per-head masks, matches generic FA on the fixture, measured speedup filed
      · gate: INK2-MEAS-1
- [ ] **INK2-PORT-2c** [non-inference, code] DSpark drafter (verify path `sample_and_accept_dspark_serial`, `server-context.cpp:5950`). Model: Inkling 2 Mini (IQ4_NL / Q8_0). Build/base: `llama.cpp-experimental-inkling2-20261122` (partial @ 3d01b5e50), forked from champion C18 `74c18e2d8`. Capture taps at visit inputs 5/23/41 + final 48, 3-layer drafter (SWA on 0,2), markov rnn head; convert drafter (no GGUF drafter published); verify must roll back 48 short-conv states. Same trigger as the speculative-decoding.md M3 monitor. Effort: 3-5 days. starts after v11 promotion (operator 2026-11-22); gated follow-up (becomes runnable when its gate closes). Take a build region claim; never compile on held quarters.
      · done when: drafter loads, serial verify accepts blocks with correct rollback, alpha measured vs MTP
      · gate: INK2-MEAS-1 GO and a GGUF drafter available or converted
      · ❄ frozen until: INK2-PORT-2d (superseded by INK2-PORT-2d)
- [ ] **INK2-PORT-2d** [non-inference] DSpark drafter for Inkling 2 Mini, refined from INK2-PORT-2c: port the Inkling2 DSpark graph and verify path from upstream PR #32218 (the atomic-engine inkling2-dspark.cpp @ fb69fff is a reference port, intake-2863), load the published AtomicChat dspark-Inkling-2-Mini-Q8_0.gguf (repo commit 30950984, intake-2866) instead of converting a drafter, and extend our existing draft-dspark spec type (DS41-C2d); verify must roll back all 48 short-conv states. Take a build region claim; never compile on held quarters.
      · done when: on the experimental branch the published drafter GGUF loads with --spec-type draft-dspark; on 3 fixed non-repetitive greedy prompts the drafter-on output matches drafter-off or its first divergence is a logit near-tie (top-2 gap logged); acceptance and decode tok/s vs drafter-off are filed here
      · gate: INK2-MEAS-1
      · supersedes: INK2-PORT-2c
      · previous_task_text: **INK2-PORT-2c** [non-inference, code] DSpark drafter (verify path `sample_and_accept_dspark_serial`, `server-context.cpp:5950`). Model: Inkling 2 Mini (IQ4_NL / Q8_0). Build/base: `llama.cpp-experimental-inkling2-20261122` (partial @ 3d01b5e50), forked from champion C18 `74c18e2d8`. Capture taps at visit inputs 5/23/41 + final 48, 3-layer drafter (SWA on 0,2), markov rnn head; convert drafter (no GGUF drafter published); verify must roll back 48 short-conv states. Same trigger as the speculative-decoding.md M3 monitor. Effort: 3-5 days. starts after v11 promotion (operator 2026-11-22); gated follow-up (becomes runnable when its gate closes). Take a build region claim; never compile on held quarters.
- [ ] **INK2-MI210-PLACE-1** [non-inference] Estimate Inkling 2 Mini placement on the MI210 plus the CPU host from GGUF tensor sizes only: bytes per token for the once-run layers (0-5, 18-23) vs the 3-pass core (6-17), HBM fit with everything resident vs core experts resident at 32k and 128k KV for np 1-8, and whether a core-resident split beats all-HBM; atomic-engine core-bank residency (intake-2863) is the design reference. Trigger, not a task: if core experts do not fit HBM at target concurrency, consider the upstream ClassLRU device expert cache (llama.cpp #31233, intake-2865) and check its HIP path.
      · done when: a table (layer group, bytes, placement, projected tok/s bound, KV GiB) and a one-line recommendation are filed under this box
      · gate: INK2-MEAS-1
- [ ] **INK2-MEAS-2** [inference] CPU quarter (q0-q2): AtomicChat Inkling-2-Mini AD-IQ4_XS and AD-IQ3_S vs ggml-org IQ4_NL, tg128 at d=0 and d=8192, 3 interleaved pairs per arm, plus mean KLD vs the Q8_0 on the INK2-PORT-1 wikitext chunk. Question: does a sub-4-bit AD quant keep KLD within 2x of IQ4_NL while cutting bytes per token by at least 15%? Publisher KLD (intake-2866) is the prior: AD-IQ2_M (KLD 0.130) is excluded. Stop-on-answer after 3 pairs; futility if KLD exceeds 3x IQ4_NL after the first pair. Reuse INK2-MEAS-1's IQ4_NL numbers as the baseline; book measured rate plus 25%.
      · done when: labelled tok/s and KLD table for the three quants filed here with a keep or drop line per quant
      · gate: INK2-MEAS-1
- [ ] **NO DETERMINISTIC COMPUTE TOOL EXISTS for a worker to route arithmetic to.** Task: add a deterministic arithmetic/compute tool to `src/tools/` (sandboxed Python eval on numeric expressions, registered for worker roles), then re-score the 3/5 reference prompts with the tool available; done when the worker's arithmetic items pass by tool use rather than by model recall.
- [ ] **WG-LFMI-2 — CPU + GPU decode, interleaved, both quants.** Report pp/tg with stddev, peak
      resident, **and tokens-per-task** — a t/s table alone is what nearly banked the wrong verdict last
      time. Reuse the harness under `benchmarks/results/scout/wg-lfm-1-20260812/` (replayable).
      Model: LFM2.5-1.2B-Instruct, Q4_K_M and Q8_0; build: production v10 (`ffc1bac82`).
      Prospective descriptive replay: three rotated CPU/GPU rounds, FA off/on, native r5
      pp512/tg128/tg512; retain native samples and separate between-launch standard deviations,
      sampled peak RSS/device VRAM with owned KFD, and completion tokens plus finish reason for
      five reference tasks on each backend/quant. Stop-on-answer when all 24 bench legs (72 cells)
      and 20 task responses are accounted for; stop-on-futility on identity, linkage, residency or
      native execution failure, STOP/deadline, or the 8 GiB process RSS limit. Capped or missing
      responses remain UNKNOWN. Gate-class = futility-only; no role-change or quality verdict.
- [ ] **WG-LFMI-3 — The decision-grade bar the original row asked for and never got**: strict task
      success, per-suite outcomes, tool-schema compliance and repair rate, reasoning/output tokens,
      retries, peak RSS, TTFT, complete wall time. Needs a `llama-server` arm so the incumbent's **MTP**
      path is exercised — `llama-bench` cannot, and every number on record so far understates the
      incumbent for that reason. Blocked on **OP-16** (host reboot) for decision-grade.
- [ ] **WG-LFMI-5 — RE-OPEN the 2.6B reasoning variant on a RESIDENCY argument, not a rate argument.**
      Raised by the operator 2026-08-12 after the 2.6B had already been rejected, and it is a different
      question from the one that rejected it. The rejection compared like-for-like hardware
      (GPU-vs-GPU, CPU-vs-CPU), which is methodologically tidy and **operationally wrong**: the
      incumbent is **CPU-served today**, and at 26.3% of the MI210 it cannot casually become
      GPU-resident, because the card already carries `architect_general`, `coder_escalation`,
      `vision_escalation` and `worker_vision`.

      | model | VRAM | % of MI210 |
      |---|---:|---:|
      | gemma4-26B-A4B Q4_K_M | 17,213 MiB | **26.3%** |
      | LFM2.5-2.6B Q4_K_M | 2,126 MiB | **3.2%** |
      | LFM2.5-1.2B-Instruct Q4_K_M | 695 MiB | 1.1% |

      Time-to-answer in the configuration each would ACTUALLY be deployed in: LFM2.5-2.6B on GPU is
      501 tok / 225.11 t/s = **2.23 s**; the incumbent on CPU is 33 tok / 19.40 t/s = **1.70 s** decode
      but **2.97 s** measured wall including prefill. That is a wash — not the 4.3x deficit on record.
      **The 15.2x token penalty is affordable precisely because the small model can be resident where
      the incumbent cannot.**

      Two caveats before anyone banks this. (1) The 3.2% figure UNDERSTATES the constraint: KV cache and
      concurrency scale with slots, not weights, so the real test is co-residency with the existing four
      GPU roles under load, not weights in isolation. (2) 2.23 s vs 1.70-2.97 s is close enough that it
      needs a measurement, not this arithmetic.

      **Weights were deleted but are exactly recoverable** — `model_registry.yaml` `lfm25_26b_q4km` /
      `lfm25_26b_q8_0` carry pinned revision `b421ad1d549afeda6a0fb2ad3a697cb5a7879adc` and both
      SHA-256 digests. Re-fetch from the ledger; do not re-derive from a fresh `main`. (re-scoped 2026-11-03 from incumbent comparator gemma4-26B-A4B: deleted; redo the residency/time-to-answer comparison against Qwen3.6-35B-A3B-MTP-Q8_0)
- [x] **RECIPE-NUMA-1 — `numactl --membind=<node>` is WRONG even for a single-region CPU grant**, and ✓ 2026-11-29 [INVALIDATED by DDR5-5600/DF-ON 539.3 vs 485.9 GB/s; superseded by POST1129-NUMA-TOPOLOGY]
      `canonical_recipe.py` has no region-scoped path to prevent it. Same cores, same binary, switching
      to canonical `--interleave=all`: **gemma +42%, LFM Q8 +80%, LFM Q4 +195%**, with stddev collapsing
      from up to **51% of the mean to under 1.5%**. The variance is the tell — membind was not
      slow-but-stable, it was unstable enough to be reported as either result. `--interleave=all` is
      correct at EVERY CPU scope.
      · note (2026-11-29 era override): post-reboot 96T STREAM read is 539.3 GB/s local vs 461.2 GB/s `--interleave=all`; re-test `--membind` vs `--interleave=all` before enforcing.
      · done when: post-2026-11-29 quarter/half/full NUMA placement A/B filed and recipe updated accordingly
- [ ] **AMSB-C390-1 — Same-harness A/B, Coder390 Q8_0-MTP vs base Qwen3.8-27B Q8_0, tool-free.** Gated on AMSB-C390-0. Both arms on our suites at two caps including the official 262,144-token reasoning cap, pinned items, n>=3 repeats at the recommended sampling, paired McNemar; columns for truncation, empty answers, reasoning tokens and DFlash2/MTP acceptance against base; tool-free suites only until SEC-EXEC-1..3 land (the headline LCB gain is likely a cap artifact: intake-2193#03).
- [ ] **AMS-TCAP-1 — A/B a thinking-on effort mode for architect_general with ThinkingCap-Qwen3.8-Flash-Next (intake-2567#record, intake-2572#record, intake-2577#record).** Thinking is off for every Flash-Next role today because the base model fell into degenerate think loops (this handoff, prep finding 4; registry reasoning_policy_observation: reasoning auto gave 0/4 final answers). A finetune that shortens thinking is therefore a candidate higher-effort mode, not a curiosity. Download the bottlecapai ThinkingCap IQ4_XS GGUF (95.5 GB; one download at a time, disk checked first) and run three arms on llama-server with the qwen38-flash-next-cpu-mtp recipe: A base UD-IQ4_XS thinking off (production), B base thinking on, C ThinkingCap thinking on, plus C2 = ThinkingCap trunk with our shared-Q8_0 MTP head versus its embedded head. Frozen 40-60 prompt set (architect planning and critique, AIME-style reasoning, about 15 tau2-style agentic turns), at least 4 seeds, paired by prompt; record accuracy, thinking and answer tokens, the degenerate-loop and truncation rate, MTP alpha, and llama-bench pp/tg in one alternating window. Decision rule: propose a thinking-on effort mode (an operator-signed stack change) only if arm C beats arm A on the reasoning family with a paired 95% lower bound above 0, has degenerate or truncated thinking on at most 1% of requests, uses at most 60% of arm B's median thinking tokens, and keeps alpha within 0.03 of base; otherwise record the null and keep thinking off.

- M6-ink2 monitor (intake-nov30-mega-batch, operator-approved 2026-11-30): Add `alesha-pro` `Inkling-2-Mini` `GSQ-RCO IQ3_S` (`11.43 GB`, 99.2% reasoning recovery, `intake-3104`) arm to `INK2-MEAS-2` once `INK2-PORT-1` lands post-`v11`.

### Backlog


- [ ] **INK2-PORT-SCHEMA-AND-PARSERS-1** [non-inference] Align `INK2-PORT-1` and `INK2-PORT-2a` to merged upstream `1,092`-tensor Inkling-2 schema (adding `#32366` `tojson sort_keys=true` and `#32381` Inkling chat parser, guarding `attn_sink_proj` / `attn_{k,v}_conv_proj` F32 exclusions and `log_scaling_n_floor=8192`, cherry-picking SWA-wrap `GET_ROWS` `2.81x` buffer fix, and wiring 4D `fa_mask` as HIP correctness oracle) (`intake-3215`, `intake-3228`, `intake-3216`).
      · done when: experimental branch builds CPU+HIP cleanly, schema test rejects incompatible `1,260`-tensor GGUFs, SWA-wrap buffer test confirms `<2%` growth, and `INK2-PORT-2a` matches 4D `fa_mask` oracle within `1e-3`
      · gate: none        · inputs: `handoffs/active/model-evaluation-queue.md` `repos/epyc-inference-research/scripts/utils/verify_ggml_linkage.sh`

- [x] **UNIFIED-QWEN-TUNE-SCRIPT-1** [non-inference] Build parameterized CPU-streaming `unified_qwen_tune.py` (`Qwen4-27B` ready) covering Stage 0 delta-geometry + DARE/DELLA `<=0.002` gate, Stage 1 `merge_tensors()` (`lm_head` Signal blend, NaN-free FP32 DELLA, `--enable-qwopus` hard-gated OFF), Stage 2 dense+sparse WSP + SHA-256 diff, Stage 3 4-metric Greedy-Soup gate, Stage 4 `maya-ik2` runtime Arditi bank (rejecting Gabliteration), Stage 5 looped check, and Stage 6 SpecZip+D-PACE DF2 (`intake-3126`..`intake-3137`, `intake-3155`, `intake-3157`, `intake-3179`, `intake-3181`). ✅ 2026-11-30 DONE (`epyc-inference-research` `b7ac4830b`; `scripts/models/unified_qwen_tune.py`): `14/14` unittest + `14/14` pytest PASS (real HF `safetensors` + `torch.bfloat16`), CLI `qwen4_27b` 7-stage synthetic dry-run PASS, `ruff` clean, `--enable-qwopus` hard-gated OFF
      · done when: CPU dry-run on synthetic multi-shard fixtures passes all 7 stage contracts, refuses `--enable-qwopus` without receipt, and verifies NaN-free 3D `conv1d` DELLA + SHA-256 edit round-trip
      · gate: QUANT-LOOPCHK-AND-GATE-1, DF2-SPECZIP-DPACE-PREP-1        · inputs: `handoffs/active/model-evaluation-queue.md` `handoffs/active/speculative-decoding.md`
  - 2026-11-30 (OP-D1 option A + OP-D2 option A operator-approved): `Jackrong/Qwopus3.8-27B-Flash` (`intake-3130`, `intake-3131`) `2026-10-27` exclusion remains in force (`--enable-qwopus` hard-gated OFF as explicit receipt-gated hook only); build `~90%` `Qwen4-27B`-reusable infra now while keeping full `21-30 MI210-h` DF2 training deferred under `DF2-FT-1` / `Qwen4-27B`.
  - 2026-11-30 (Checkpoint #8, `epyc-inference-research` `b7ac4830b`, `progress/2026-11/2026-11-30.md` §6): Landed `scripts/models/unified_qwen_tune.py` + `tests/test_unified_qwen_tune.py` covering all 7 CPU-streaming stage contracts (`qwen4_27b`-parameterized). Verified `14/14` unittest (real HF `safetensors` + `torch.bfloat16`) + `14/14` pytest PASS, CLI `qwen4_27b` 7-stage synthetic dry-run PASS, `ruff` clean, OP-D1 `--enable-qwopus` hard-gated OFF without receipt, and Gabliteration/OBLITERATUS rejected.

- [ ] **INK2-INKBLOT-ART** [non-inference] Build a matched IQ4_NL artifact pair from the pinned Base and Inkblot releases and produce a per-tensor change and conversion manifest for the CPU comparison.
      · done when: Both input shard hashes, all 1,244 named tensors, comparison classifications, quantizer and converter revisions, output hashes, tokenizer and template identities are recorded. Unexpected expert or vision changes and any conversion drift have explicit dispositions.
      · gate: none        · inputs: `research/deep-dives/intake-inkblot-20261127/intake-3026.md`
- [ ] **INK2-INKBLOT-PAIR** [inference] Compare reloaded Inkling Base and Inkblot at three passes on the same CPU quarter using the frozen 64-item held-out manifest, complete paired outcomes and matched decode timing.
      · done when: A result exists for every expected ID and arm, including failures, with source and build digests, per-item outputs, matched profile, paired counts and the predeclared decision.
      · gate: INK2-INKBLOT-ART, INK2-MEAS-1        · inputs: `research/deep-dives/intake-inkblot-20261127/intake-3026.md` `research/deep-dives/intake-inkblot-20261127/intake-3027.md`
- [ ] **INK2-INKBLOT-SLOTS** [inference] Validate the MI210 indexed-bias port on matched native Base prompts with one and two active requests on the same two-slot server before interpreting Inkblot outputs.
      · done when: The same 12 frozen tool IDs have raw outputs, slot and stop records under both occupancy settings, plus recorded backend residency and a repeat or parity verdict for every ID.
      · gate: INK2-PORT-2a        · inputs: `research/deep-dives/intake-inkblot-20261127/intake-3029.md` `research/deep-dives/intake-inkblot-20261127/intake-3030.md`
- [ ] **INK2-GSQ-BASE-SCREEN** [non-inference] Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked.
      · done when: INK2-GSQ-BASE-SCREEN.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition under the acceptance conditions above.
      · gate: none
      · inputs: research/deep-dives/intake-nov28-gdn-serving/intake-3038.md

## Track: delta-mem-reproduction
- [ ] Gate 2 MemoryAgentBench accuracy reproduction - GPU-only (CPU-infeasible)
  - 2026-11-01 v3 draft: `codex-ni-inf12-gate2-triton36-v3-20261101` retains the complete 22-source/two-arm official matrix (3,671 records per arm) and the original ±20% of 1.31× decision. Draft manifest SHA-256 `2cb7347069c7e862a6ea1c753d424d5a40728e29196c1efee7d2d938c3fac029`; source/test inventory in `/mnt/raid0/llm/tmp/codex-ni-native-successors-20261101/REVIEW.json`. Host controls bind the separate actual 67,283 and 258,333-token native events and STOP/drain path. No installed v3 owner route, real fixture receipt, full matrix or accuracy verdict; Gate 2 stays open. [no-belief: source preparation only]
  - 2026-11-01 audit (separate attempts; diagnostic only, no tick): R13 attempt `20261031T210259Z-128495` ran during `Accurate_Retrieval/eventqa_131072/base` and ended `rc=75` at 21:30:31Z after a 1,800s grant began 21:02:59Z. `STATE.json` records `work_started=true`; `job.log` records `stop_reason=work-deadline`, child rc143 and direct-child reap, but descendants were not censused. No attempt-local native JSON/JSONL is retained and the number of completed official items cannot be attributed to this attempt. Its archived terminal is `compute-flags/grants-archive-ws58/codex-ni-inf12-gate2-triton36-r13-20261030.ended.keeper-1793482232`; do not synthesize a current `.ended` or assign the shared output tree to this attempt. This is distinct from attempt `20261101T003829Z-2260396` (00:38:29Z), whose 444-line shared JSONL line count also does not establish completed official records. Preserve both identities/exposures. Any continuation uses a fresh ID after owner boundary and verifies pins and every resumable output row/hash before reuse; denominator remains 3,671 official records per arm (7,342 total). No Gate 2 score or verdict. [no-belief: attempt audit and partial evidence only; no complete measurement tuple] [Durable evidence](../../artifacts/compute/ni-inf12-yarn-prep-20261101/README.md).
  - 2026-10-30 14:38 UTC (R13 T1 repair): actual normal launcher emitted diagnostic admission and `START` at 14:38:33Z; native `Accurate_Retrieval/eventqa_131072/base` began at 14:38:56Z under the 14:38–15:08Z grant. This is a started native attempt, not a full-result summary or Gate 2 verdict. The original population and recipe are unchanged; full-context repair and Gate 2 remain open; no checkbox tick. Current launcher evidence: `/mnt/raid0/llm/tmp/compute-flags/ready/codex-ni-inf12-gate2-triton36-r13-20261030.launcher.out`. Earlier pending/ghost status in the R13 owner draft is superseded by these later events. [no-belief: started attempt only; no completed full-task result]
  - 2026-10-28 (ws58 results filing, diagnostic, no tick): `codex-ni-inf12-gate2-triton36-r6-20261028` (GPU, pin `809e93f2`) PARTIAL rc 75 at 23:22:32Z (`work-deadline`, child reaped, STATE `partial`, 1635 s wall; launched 22:55:15Z, first question 22:55:35Z). `Accurate_Retrieval/eventqa_131072/base` completed 16 records (record_index 0-15, contiguous, 16/16 resume-integrity hashes valid, one run_fingerprint `5536036d`); delta arm not started. Interim sample-weighted metrics over those 16 only: exact_match 0.6875 (11/16), substring_EM 0.6875, eventqa_recall 0.6875, F1 0.8135, rougeL_F1 0.8284, ~97 s/question (1554 s query time). Comparison with the r4 partial (scratch `codex-ni-inf12-g2-20261028/outputs/full-results-5e65*`, pin `5e6515c4`, same source/arm): 68 records, EM 0.8088, F1 0.8791, ~97 s/question; r6's 16 records are the same questions as r4's first 16 (record_index 0-15) with byte-identical outputs on 16/16, so the EM gap (0.6875 vs 0.8088) is a question-mix effect of n=16 vs n=68, not a regression, and the per-question rate matches. Resume: r6 should resume at record 16 in a next window with no code change (launch.sh/job.sh sha256 unchanged from the READY row, no STOP file, same pin and run_fingerprint, evaluator verifies identity and integrity of every existing row before continuing); this is by code inspection and a validation of the on-disk rows, not an observed resumption, and r4/r5 outputs cannot be resumed by r6 (different pin). Keeper: `REARM-SKIP codex-ni-inf12-gate2-triton36-r6-20261028: no unambiguous ws58-launcher*.out in /mnt/raid0/llm/tmp/codex-ni-inf12-g2-20261028-r6` at 23:23:43Z; no REARM-OK for this id, so the next window is not armed until the owner supplies one. Diagnostic only (predeclared rule: raw metrics, no threshold); Gate 2 remains open. [belief: cc]
- [ ] Gate 3 magnitude: wider LoCoMo eval (25-50 samples) - GPU-realistic
  - 2026-11-02 preparation: the existing `deltamem/eval/locomo_delta.py` supports GPU and the 5-conversation × 5-question scope, but deletes its progress JSONL at startup and writes final JSON only after both arms; it has no safe interrupted-run resume. Use an isolated output namespace and first publish a bounded GPU compatibility/rate diagnostic with pinned inputs and an explicit diagnostic rule. The 25-question paired result cannot establish the full-test magnitude. Launcher, protocol and rowflow requirements are being prepared independently; no GPU row or accuracy result exists yet. [no-belief: source inspection and planning only]
- [ ] Phase 2: M.3 KV-Extension prototype on Qwen3.6-35B-A3B-MTP-Q8_0 worker_general, A/B vs SQLite B1 (re-scoped 2026-11-03 from gemma4 worker_general: deleted; now Qwen3.6-35B-A3B-MTP-Q8_0 worker_general)
- [ ] Phase 3: full delta-mem GGML op + cross-session persistent bank (gated on Phase 2)

## Track: ernie-image-turbo-evaluation
- [ ] GPU/MI210 rebench of the 8-step distilled DiT via ROCm/HIP path (operator-approved, measure-not-extrapolate) Follow-ups after the rebench (absorb three rows): matched-prompt Qwen-Image-2.1 vs ERNIE comparison with admissibility recorded; the live content-filter audit (--execute); the 20-prompt EN/ZH typography spot-check against the 0.9655 self-report.
  - **Build ready 2026-09-16 (sub-gpu-prep; run still open):** sd.cpp worktree
    `/mnt/raid0/llm/worktrees/sub-gpu-prep-stable-diffusion.cpp` (`sub/gpu-prep-20260916` @ `a54f50c`, base `90e87bc`),
    build `build-rocm-gpuprep-20260916` (shared ggml, HIP gfx90a, ROCm 6.2; sd-server sha256 `5335caad…4862`),
    carrying the ggml FP8 guard and a ROCm f32 fix on ERNIE `to_out.0`/`linear_fc2` (`SD_ERNIE_ROCM_F32=0` disables it
    for A/B). `verify_ggml_linkage.sh` PASS (all four ggml libs inside the build dir). Runner recipe (port 18190,
    768–1024² × 8 steps × 3 repeats, fix on/off, blank-PNG metric, VRAM sampled during the run):
    `RUNNER_RECIPE.md` in the worktree. Prod `build/` and `build-hip/` untouched.
  - **RUN 2026-09-16, 14:21–14:30Z (sub-gpu-runner; collected by sub-gpu-collect).** Result: **the f32 fix is
    REFUTED**, by the recipe's own rule ("B still blank at 1024²"). Box NOT ticked: there is no valid 1024² GPU
    number.
    - **Evidence.** Research main `cf05eefc`, `data/ernie-rocm-rebench-20260916/`. PNG sha256s are in
      `requests.jsonl`; the images themselves are not committed.
    - **Admissibility.**
      - 23/23 requests returned HTTP 200.
      - The server pid was listed in KFD in every sample of every request.
      - The log shows `found 1 ROCm devices` / MI210, and params load with `RAM 0.00MB`.
      - Peak VRAM: 25.5 GiB with the patch ON, 19.0 GiB with it OFF.
      - Peak KFD count 1. The linkage receipt PASSes.
      - sclk dipped to 1295 MHz.
    - **Results.** 8 steps, seed 2026072732, n=3 per cell. Every cell was bit-identical across its reps, so
      the spread is zero.

      | shape | patch ON gen s | patch OFF gen s | output |
      |---|---|---|---|
      | 768² | 16.3 | — | good |
      | 896² | 23.0 | 20.3 | good |
      | 960² | 26.9 | — | good (visually checked) |
      | 1024² | 30.2 | 26.5 | **uniform white** (mean 255, sd 0, 33 KB), ON and OFF |
      | 832×1248 | 30.4 | — | **uniform white** |

    - **Reading.**
      - The patch does not fix the ≥1024² white output, and it costs about 13% (896²: 23.0 vs 20.3 s).
      - 960² is now non-blank with the patch ON, where the 2026-07-19 build was blank at ≥960². Patch OFF was
        not run at 960², so that change cannot be attributed to the patch.
      - Per the recipe, no headline speedup is computed.
    - **Belief kernel.** No write hook; covered by VB-GPU-RUNNER.
  - **Recipe §5 follow-ups A/B, 2026-09-17, 02:30–02:55Z (sub-s5-topup chain8; sd.cpp `f3a7fe95`, build
    `build-rocm-variants-20260916`, sd-server sha `d33cbe6f…`, RUNNER_RECIPE §8). Result: NO variant FIXES.**
    Box NOT ticked: there is still no valid 1024² GPU number.
    - **Evidence.** Research main `ca8c63d6`, `data/gpu-mi210/ernie-image-turbo-hip-variants-20260917/`
      (`verdict.json`, `requests.jsonl`; PNGs not committed).
    - **Admissibility.**
      - 55/55 requests returned HTTP 200, with the same prompt and seed as `cf05eefc`.
      - All 5 servers were resident, and each knob echo matched its variant.
      - Each teardown was a SIGTERM on the driver's own PID, confirmed dead.
      - Prod CPU sd-server pid 910274 was untouched and is still alive.
    - **Pre-registered verdict.** FIX requires 1024² and 832×1248 non-blank on every rep, AND 768–960² good.

      | variant | 1024² + 832×1248 non-blank | 768–960² guard | verdict | 896² gen s vs off (19.44) |
      |---|---|---|---|---|
      | off (`F32=0`) | 0/6 | 768 ✓, 896 ✓×3, **960 blank ×3** | BASELINE (defect reproduced) | — |
      | f32 (narrow, default) | 0/6 | not run | DOES-NOT-FIX | — |
      | wide | 0/6 | 768 ✓, 896 ✓, 960 blank | DOES-NOT-FIX | 27.66 (**1.42×**) |
      | outscale (1/16) | 0/6 | 768 ✓, 896 ✓, 960 blank | DOES-NOT-FIX | 19.70 (**1.01×**) |
      | wide+outscale | 0/6 | 768 ✓, 896 ✓, 960 blank | DOES-NOT-FIX | 1 rep 27.89 (≈1.43×, not the 3-rep cost cell) |

    - **Reading.**
      - The missing cell, patch-OFF 960², is blank. With the same seed and prompt, the 2026-09-16 narrow-ON
        960² was good. So the narrow f32 patch moved the blank threshold from 960² to 1024², a cross-build
        comparison on the same default code path.
      - Neither the wider f32 set nor the out-proj scale extends that shift. Both are blank at 960² again.
      - The white output at ≥1024² is not fixed by any precision change on the DiT linears.
      - Recipe §5 is exhausted. The next hypothesis has to lie outside those linears, for example the VAE decode
        or the attention/FA path at the larger sequence length. It needs a new build plus prep, not a re-run.
    - **Belief kernel.** No write hook; covered by VB-GPU-RUNNER.
  - [ ] **ERNIE-ROCM-NEXT — prepare the next ≥1024² white-output hypothesis outside the DiT linears** (VAE
        decode, or the attention/FA path at the larger sequence length): a new sd.cpp build and a
        pre-registered A/B, zero-inference prep first. The run waits for the operator to lift the 2026-09-17
        GPU hold. Filed 2026-09-17 from recipe §5 being exhausted (`2026-09-16-sub-s5-topup.md`).
- **[declined: operator 2026-11-03 model-audit: superseded by the production image backend Qwen-Image-2.1 (bilingual, cut over 2026-09-24)]** Re-litigate FLUX.1-schnell alternative if bilingual long-form in-image text not needed by product

## Track: minddr-deep-research-mode

### MindDR Deep Research Mode
- [ ] MD-9 A/B test sentinel suite with deep_research_mode 0/1 (>=+5pp gate, INFERENCE-GATED) On a durable >= +5 pp pass: the one-line request-dispatcher wiring (feature_flag && is_research_like -> run_minddr) and the MD-14 architect role refactor; include the rubric-as-execution-interface prompt variant as an arm (absorbs three rows).
- **[declined: ws58 2026-11-03 content-review: merged into MD-9 as its consequence]** Request-dispatcher 1-line wiring (feature_flag && is_research_like -> run_minddr) once MD-9 passes [too-big: prerequisite MD-9 is an incomplete inference-gated handoff experiment]
- [ ] Operator-review candidate: capture search trajectories (query, URL, snippet) on deep-research eval runs so question-context / answer leakage can be audited post hoc — our SearxNG JSON path already returns `engines[]`/`score`, making this nearly free. [intake-877]
  - 2026-11-02 operator decision: Capture (decisions-batch2-4-20261102.json)

## Track: minimax-h3-video-generation-evaluation
- [ ] **Scope decision (operator)**: is video generation a product need at all? If not, close this
      handoff — the download is 165 GB on a 92%-full volume, so "interesting model" alone is not a reason. If approved (absorbs six rows): re-check disk headroom, download model_index.json + Ref2VA/* + the beta4 INT8 transformer (~165 GB), serve on the MI210 via SGLang or ComfyUI (confirm single-MI210 feasibility), run a 768p smoke on a small prompt set recording wall-clock/VRAM, audit local output with a content filter, file the intake row, and record the Excluded-Territories license constraint before any production use.
- **[declined: ws58 2026-11-03 content-review: conditional on the operator's scope answer]** If scope approved: re-check disk headroom, then download `model_index.json` + `Ref2VA/*` + the
      beta4 INT8 transformer (~165 GB total)
- **[declined: ws58 2026-11-03 content-review: conditional on scope]** Serve on the MI210 stack via SGLang or ComfyUI (reference deployment is 4×GPU ulysses-degree 4 —
      confirm single-MI210 feasibility with the INT8 transformer before committing; ~2.4 GB/K GPU not
      transferable from the SGLang cookbook without measurement)
- **[declined: ws58 2026-11-03 content-review: conditional on scope]** 768p quality smoke on a small prompt set (T2VA + FL2VA + Ref2VA cases from the model card's
      reproducible scripts); record wall-clock, VRAM, failures
- **[declined: ws58 2026-11-03 content-review: conditional on scope]** Content-filter audit of local output (hosted moderation does NOT apply locally)
- **[declined: ws58 2026-11-03 content-review: conditional on scope]** File the research-intake row when adoption is decided (none exists yet — created directly at
      intake, mirroring intake-937 for ERNIE; verdict will be `new_opportunity` or `already_integrated`)
- **[declined: ws58 2026-11-03 content-review: conditional on scope]** License compliance note for any production use: US/EU/UK/KR are Excluded Territories — use there
      requires the MiniMax application; guardrail-bypass via uncensored LoRAs is an AUP #5 breach
      (governance note only; does not gate the capability evaluation)

## Track: qwen-mtp-llamacpp-port
- [ ] **P6b** Operator-gated v10-champion (`ffc1bac82`) experimental model-load + gate bench on `/mnt/raid0/llm/models/Qwen3.6-35B-A3B-MTP-Q8_0.gguf`, with matched Q8_0 no-spec vs MTP arms; then the parent T3/T4 benches.
  - 2026-11-02 operator decision: Re-scope to the current (v10) champion and run (decisions-batch2-4-20261102.json) (re-scoped 2026-11-03 from Qwen3.6-35B-A3B Q4/Q4-MTP pair on fresh v8: Q4 deleted, v8 superseded; per operator 2026-11-02 now Qwen3.6-35B-A3B-MTP-Q8_0 on the v10 champion)
- **[declined: ws58 2026-11-03 content-review: optional and low EV by its own text]** **P7 (optional): FR-Spec draft LM-head vocab-trim** (intake-740), only after P6b and only from the v10 champion experimental surface. Build an EPYC-workload-matched frequency map, retain byte-exact temp-0 validation, and measure end-to-end before adopting; historical #22673/EAGLE3 reconciliation assumptions do not apply. (re-scoped 2026-11-03 from fresh v8 experimental surface: superseded, now the v10 champion experimental surface (with P6b))

## Track: strand-rust-coder-rustevo2-verification
- [ ] Phase B single-instance RustEvo2 bench (USER APPROVAL REQUIRED) - Strand, Qwen2.5-Coder-14B base, Qwen3.6-35B-A3B-MTP-Q8_0 worker, sequential (re-scoped 2026-11-03 from gemma4 worker: deleted; now Qwen3.6-35B-A3B-MTP-Q8_0 worker)
- **[declined: ws58 2026-11-03 content-review: merged as its scoring step]** Phase C score table + decision matrix disposition; report base-model number to isolate fine-tune delta
- **[declined: ws58 2026-11-03 content-review: merged as its disposition step]** Push GO/NO-GO disposition into intake-616 and flip swarm-dataset-distillation status if GO

## Track: meq-carve-gpu-serving-tie-in-program
- [ ] **P3-5 (NEW 2026-10-20) — re-seat the bake-off arms; P3-1 cannot run as written.** All three gpu_shadow_lane tenant GGUFs were deleted in the operator-approved 2026-10-20 disk reclaim: stock `Qwen_Qwen3.6-27B-Q8_0.gguf`, FF `Qwen3.6-27B-Fable-Fus-711-...-Q8_0.gguf` and its `-MTP-Q8_0` build (graveyard rows in the research registry, research `2bc4fe3ca`). The served 27B is now Qwen3.8-27B (operator: "we use qwen3.8 now"). Choose the new arms (e.g. the on-disk Qwen3.8-27B Q8 MTP, or a re-download) as a decision package for the operator. Then update `orchestration/gpu_shadow_lane_tenancy.yaml`, `gpu_shadow_lane_np_ceiling.yaml` (new np_ceiling rows need measurement) and `scripts/server/gpu_shadow_lane.py` `TENANT_CANDIDATE_MODEL`, which carry dated deleted-weights comments since orch `9fbcbcf3`.
  - [Arm-selection decision package](../../docs/design/gpu-serving-p3-5-arm-selection.md): recommends Qwen3.8-27B versus the existing A4 bridge as a sequential control, subject to artifact and recipe verification. The operator's arm choice remains outstanding; neither this recommendation nor the incumbent's presence authorizes configuration or traffic changes.
  - 2026-11-02 operator decision: Qwen3.8-27B vs the A4 bridge as sequential control (package recommendation) (decisions-batch2-4-20261102.json)
- [ ] **GPU-PLT-1 — LoopCoder-v2 (7.6B PLT coder, Apache-2.0) quality screen on the MI210 through transformers custom code, before and independent of the GGUF port (intake-2584#record, intake-2571#record).** Load Multilingual-Multimodal-NLP/LoopCoder-V2 at the pinned HF sha b87cf3a (BF16, 7,615,749,680 params, 15.2 GB, fits the about 19 GiB headroom beside :8083 without a KV problem) in an isolated venv with the transformers version its configuration_iquestpltcoder.py needs (Ouro needed 4.57.x, the research venv has 5.15.0: do not assume); confirm torch.version.hip and bf16 on gfx90a first; read config.json to see whether the loop count is a config field (the paper trains R=1..4 as separate models, so a forced R=1 on the released weights is not the paper R=1). Frozen inputs: HumanEval+ (164), LiveCodeBench subset released after the model cutoff (n>=200), BigCodeBench-hard subset, plus the frozen coder-suite items used for coder_escalation (cruxeval and the others E-7 scored: math 85.0, mmlu_pro 27.5, gpqa_diamond 47.5, cruxeval 22.5 at terse template 1443ea9ab4bb). Arms: LoopCoder-v2 as released; incumbent coder_escalation Qwen3.8-27B Q8 on :8083 (same harness, thinking off and medium); frontdoor Qwen3.6-35B-A3B on CPU; size control Qwen3-4B-Instruct-2507 (on disk). Controls: frozen items and scorer hashes, incumbent baselines, per-item raw outputs, 2 seeds, full denominator, rule below. Replication check against the paper own table: R=2 reports HE+ 84.1, LCB 35.4, BCB 46.1 and SWE-bench Verified 64.4 (harness unnamed, single seed, vendor-authored); accept the replication if HE+ >= 80 and the LCB subset score is within 5 points of the paper 35.4 after harness adjustment stated. Decision rule: open the serving legs of GPU-PLT-2 (agentic SWE-40 on the same scaffold that scored Qwen3.8-27B 21/40 = 52.5%, shadow lane only) if pooled pass@1 over HE+ and LCB is non-inferior to Qwen3.8-27B within 8 points (paired bootstrap lower bound) or the replication check passes; otherwise record NO-GO with the table (the port of GPU-PLT-2 still completes as parity work). Arithmetic that motivates it: at np=16, C=8k, Q8 (about 8.1 GB incl. head, KV 56 KiB/token f16 because later loops share loop-1 KV and keep only a 64-token window) a PLT-2 step is about 15.2 GB / 1433 GB/s = 10.6 ms bandwidth vs 2.5 ms compute at 32 rows, i.e. 1,510 tok/s ideal aggregate (about 600 derated by the 27B np8 ratio 157/400), vs 94 tok/s live at 4 concurrent on the 27B. [check: which lineup role would LoopCoder-v2 be a candidate for, against which incumbent and threshold? Same question as mi210 GPU-PLT-2; if none, retire]

## Track: meq-carve-glm52-reviewer-capability-gates
- [ ] **GC-6 — Evaluate the two-axis reviewer split** (model-agnostic; carries over to the 2026-09-22 DeepSeek-V4.1-Flash retarget unchanged) (intake-1304, intake-1305; 2026-09-07). Split
  review into two independent reviewers — one checks that the artifact *says what was asked*
  (faithfulness), the other checks *quality* — with both required to approve, against our current
  single-reviewer gate. The source ran this at scale: reviewers were 13,602 of its 30,046 agent runs,
  i.e. 45% of all runs were review passes, which is a real cost this evaluation must price. **Weigh
  it against the counter-evidence in the follow-up system:** stricter review there produced an
  adversarial dynamic in which workers "hide axioms in increasingly subtle ways", so the question to
  answer is whether a second axis buys fidelity or merely displaces evasion into a subtler form.

## Track: meq-carve-typed-decision-plane
- [ ] **TD-23.D1 — Prepare d1-2B as TD-23's local compact decision backend, behind parity and batch-invariance gates (intake-2582#record, intake-2581#record, intake-2593#record, intake-2595#record, intake-2602#record).** Build a scratch upstream llama-server on llama.cpp-experimental from a fresh production tip that contains the /v1/systemone endpoint (PR 29818, merge a4cb4c61) as a measurement instrument, not a port onto v10; include the non-causal ubatch fix (PR 30408) only if the screened model is non-causal; read the LFM Open License v1.0 first. Before any quality number: (1) parity gate, the same d1-2B GGUF at BF16 and Q8_0 on CPU and on HIP, stop on any argmax flip or a worst probability difference above 2.2e-2; (2) batch-invariance gate, request alone at np 1 versus the same request co-batched at np 3 with shorter, longer and identical companions and across two batch cuts, threshold 1e-3. Run the screen at np 1 per decision server until an upstream hybrid-prefix fix lands, and pin np, n_batch and n_ubatch in the receipt. Only choice, score and noul answers are served. When CJ-15 and HS-TD-4 exist, d1-2B Q8_0 is the TD-23 local backend arm against the constrained incumbent on the sealed row-pinned workload.

## Track: meq-carve-fable5-window2-findings-05c-mi210-lever-category-matrix
  - [ ] **VL vision-encoder prefill baseline — the unrun half of A3.** 2026-08-12 ran the BGE encode half only (13 GPU points, `artifacts/gpu-aux-baselines/a3_bge_mi210_20260812.jsonl`, commit `182f30b6`): bge-m3 Q8_0 and f16 land within noise at every sequence point, so **the quant lever is inert on encode** and buys memory, not speed. The VL prefill half was never run and is the compute-bound MFMA regime where L16's bf16-vs-Q8 crossover is actually testable — the row's own ⚙︎corrected note says VL prefill, not the decode tail, is the correct auxiliary analog. Needs a dedicated encoder-timing harness and a GPU window. Local starting pair: `/mnt/raid0/llm/models/lmstudio-community/Qwen3-VL-30B-A3B-Instruct-GGUF/Qwen3-VL-30B-A3B-Instruct-Q4_K_M.gguf` and `mmproj-Qwen3-VL-30B-A3B-Instruct-F16.gguf`. Prepare fixed image inputs and measure vision encoding separately from decoder prompt processing; the production `libmtmd.so` contains the native `image slice encoded in ... ms` timing string. Bind binary and model provenance and sample GPU residency during the run. The available projector is F16 only, so a Q8-versus-bf16 projector crossover is not established by this baseline.
- **[declined: ws58 2026-11-03 content-review: a lever-category note, not a task]** **ASR / speech encoder-decoder** (Whisper large-v3-turbo) — conv frontend + bidirectional encoder + cross-attention decoder fits none of the 6 buckets.

## Track: meq-carve-reboot-gated-inventory-and-staging
- [ ] **S-06 — Build the ThinkPRM-1.5B Q4_K_M GGUF and land the EV-5 wiring** (HF pull →
      `convert_hf_to_gguf.py` → `llama-quantize`; `orchestrator_stack.py` sequential-load config;
      `eval_t2()` uncertain-question selection + P(yes) extraction; wire the existing
      `check_cross_family()`). Zero inference; it is the acknowledged blocker on the largest gated
      cluster.

## Track: meq-carve-repl-turn-efficiency
- [ ] Add the intake-537 **open-source-hardened RLM system prompt** (tuned on Minimax-M2.7 / GLM-5.1 — the only RLM prompt in the corpus tuned for open-weight drivers) as a third A/B arm beside the promoted SkyRL child prompt. Its distinctive lever is a **verbatim-slice return** instruction that suppresses sub-agent decode.

## Track: paw-compiled-specialists

### PAW Compiled Specialists — compile-once fuzzy functions on the local stack
- [ ] **PAW-2 — Self-hosted compile spike on the target host.** Run the MIT self-hosted compile server (intake-1481#00) with pinned weights (intake-1478#00), mapper and SDK; prove one end-to-end compile producing a modern GGUF-ZIP .paw, then one local call. Measure compile wall time, peak RAM, disk. Document the Compact GPT-2 canonicalization caveat (intake-1481#05) and whether CPU-only execution is workable before MI210.
  - 2026-10-29 (ws58 filer A): `inf76-paw2-20261029` rc0 00:56:25Z, CPUs 24-47, CPU only. The filing manifest has no `decision_rule` (the row says "n/a (feasibility only)"), so this is filed against the box text as a diagnostic observation. One end-to-end compile with the pinned standard compiler (`paw-4b-qwen3-0.6b-20260407`, LoRA kind, pseudo-generator Qwen3-4B max512) produced a modern GGUF-ZIP bundle (`bundle.paw`, 21.8 MB: `adapter.gguf`, `prompt_template.txt`, `meta.json`, `pseudo_program.txt`), and one local SDK call on the `qwen3-0.6b-q6_k` interpreter returned output (`positive`). Measured: 108.0 s wall for compile plus call; sampled process-tree peak RSS 6.16 GB (666 samples, transients can be missed); program store 125.3 MB; compiler weights 8.2 GiB on disk. Meaning: CPU-only compile and execution work on this host before the MI210. Not ticked: the Compact GPT-2 canonicalization caveat (intake-1481#05) is not yet written up here. Evidence `/mnt/raid0/llm/tmp/inf76-paw-runtime-20261029/results/real-1793235276*/result.json`. [belief: cc]
    - **[declined: ws58 2026-11-03 content-review: merged as its caveat]** **PAW-2-fu1 (filed 2026-10-29):** write the Compact GPT-2 1024/2048 canonicalization caveat (intake-1481#05) into this handoff, then tick PAW-2; give any further PAW row a `decision_rule` (this one had none).
- [ ] **PAW-3 — Evaluate compiled programs on FuzzyBench (internal, unlicensed).** Build the eval manifest for `fuzzy_bench_verified` (1479) and record standard-vs-compact capability on our own task slices; replicate the abstention experiment (semantic 3-class vs thresholding) per intake-1482. WIRE THE VIDYA ADAPTER BEFORE THE FIRST RUN (VB-TDP-1).
  - 2026-10-29 (ws58 results filing batch B, diagnostic observation, no tick): `inf76-paw3-abstention-20261029` rc0 complete 01:50:27Z, CPU 24-47, 27 s worker wall, 100/100 cases. It is a prospective re-run of the abstention experiment on the author-labelled 100-case landlord set (intake-1482#record), not on our own task slices; original-archive byte identity is unproven. Binary first-token accuracy 97/100. Semantic 3-class: 88 decided, 12 unsure, 0 invalid; accuracy on decided 87/88 (0.989). Confidence thresholding catches 0 of the 3 baseline errors at 0.60-0.95 (1-12 abstentions) and 1 of 3 at 0.99 (22 abstentions); kept-case accuracy stays 0.966-0.974 at every threshold. This matches the record's direction: semantic abstention works and logit-confidence thresholding does not. No predeclared rule (FILLERS: "n/a (prospective single-domain observation)"), so it is a diagnostic observation. Native record sha `e46ec1b5bd52…`, `claim-tuples.json` sha `a02541ad84d8…` (8 tuples, all graded Judged/Located OBSERVATION) under `/mnt/raid0/llm/tmp/inf76-paw3-abstention-20261029/results/real-179*/`. PAW-3 stays open: the FuzzyBench own-slice evaluation has not run. [belief: cc]
