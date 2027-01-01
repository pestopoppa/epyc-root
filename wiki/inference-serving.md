# Inference Serving

**Category**: `inference_serving`
**Confidence**: verified
**Last compiled**: 2027-01-01 (OP-34, Dec 30-Jan 1 intakes). Earlier: 2026-11-27 (W66 and recurrent-depth serving). Earlier: 2026-11-18 (wrap-up sweep). Earlier: 2026-11-17 (operator wiki sweep, see final Compiled Update). Earlier: 2026-11-03 (wrap-up compile sweep). Earlier: 2026-11-02 (scoped M4 preparation). Earlier: 2026-11-01 (intake backfill, IDs ≤2060, workspace-58). Earlier: 2026-11-01 (10-31 intake deep dives, workspace-58). Earlier: 2026-11-01 (operator wiki sweep 2, workspace-58). Earlier: 2026-10-31 (operator wiki sweep, workspace-58): GPU-ZOS-2.3 serial correctness PASS, GPU-LEAK-1e one-factor table, KVU source repairs, W5s/HSF qualification states. Earlier: 2026-10-28 (workspace-58 wrap): M4 recut C2 control and quarter timings; M4 preparation boundaries. Earlier: 2026-10-28 (owner-scope full-wrap delta): serving-trace LB6, run13/M4, and HIL preparation boundaries remain distinct from native inference outcomes. Earlier: 2026-10-27 (operator wiki sweep, workspace-58): UFH14 parse-off CONFIRMED +21.51 pp, the HSF-5.P mirror findings and revival checklist, the indicative Nemotron Bolt numbers, and the executor.py kernel-path note. Earlier: 2026-10-27 (WS58 scoped wrap-up): HSF C5 model-free repair validation and its claim boundaries are recorded. Earlier: 2026-10-24 (wrap-up sweep 26, operator /wrap-up evening): request-local prompt and output token accounting (EVL-37 S4-T2) lands with explicit unknowns. Earlier: 2026-10-24 (wrap-up sweep 25, workspace-58 convergence delta): M4.2 PASSES on a same-window paired C2. Earlier: 2026-10-24 (wrap-up sweep 22, 3c4ca599 delta): the cache-idle-slots penalty is restore transfer count, GPU-ZOS-2 gets a knob instead of async lag, and M4.2a fails against a cross-day band. Earlier: 2026-10-24 (wrap-up sweep 9, delta over 2026-10-23). Earlier: 2026-10-23 (wrap-up sweep 19, workspace-f8: production :8083 argv does not leak (GPU-LEAK-1d); how eval harnesses fence the scratch-shape leak). Earlier: 2026-10-23 (wrap-up sweep 19, workspace-58: GPU-LEAK-1 does not reach the production :8083 argv). Earlier: 2026-10-23 (wrap-up sweep 18, workspace-f8: v10 GPU build leaks ~0.33 GiB VRAM per request on a long-context scratch server). Earlier: 2026-10-22 (wrap-up sweep 14, 3c4ca599: chat-parser failure modes and the interim prefix-cache baseline). Earlier: 2026-10-22 (wrap-up sweep 10: 60-820x is a transfer bound, replay and prefix guards). Earlier: 2026-10-22 (wrap-up sweep 8; wrap-up sweep 7: RAM booking, queue semantics, D4 root cause). Earlier: 2026-10-21 (wrap-up sweep 5: earlyoom session kills, compute fillers, C2 re-gate, GPU frontdoor ruling). Earlier: 2026-10-21 (wrap-up sweep 3 delta). Earlier: 2026-10-20 (wrap-up sweep 2: slot fabric, placement, GPU lane). Earlier: 2026-10-07 — reviewed source backlog. Previous compilation metadata: 2026-10-03 (wrap-up compile: STACKCHG-DFLASH2 — :8083 on DFlash2 at 44.30 GiB, Qwen3-VL-30B to cold CPU; per-call serving telemetry live and the chat-stream `prompt_eval_ms=0` bug fixed; the prefill/decode-share analysis; `start --dry-run` and runtime-flag-persistence incidents; ARCHSWAP-4 done); previous: 2026-09-29 (wrap-up compile: ARCHSWAP applied with the 27B as architect_critic on :8083; the champion HIP A/B aborted on over-strict checks and the GPU-check rules learned; SW-9 on GPU unexercised; 27B concurrency vs the unified KV pool); previous: 2026-09-26 (orch prior-art intake: v10 llama-server capacity-signal map, internal slot record, HSF-1 swap-cost receipts, session-quiescence swap amendment, KVU-14 gated on G5); previous: 2026-09-24 (late, main-ak-seat: KVU-11b decided D, no change to the CPU speech layout; the speech/CPU-LLM collision is a known, accepted hazard); earlier: 2026-09-24 (wrap-up #4, main-ak-seat: overflow handling and the gate fix merged; cache-ram live; contention matrix re-benched); earlier: 2026-09-24 (shared-KV-pool serving: llama-server v10 admits against the slot's `n_ctx` only, aborts every in-flight request on pool exhaustion, and has a FIFO prompt cache with no LRU; the orchestrator overflow branch `feat/context-overflow-handling-20260924` @ `8bbe2a3c` (80 tests, not merged, OP-55 pending) adds token admission against live `/slots`, adaptive decode reservation, bounded queue → 503, `max_tokens` clamp and typed 413/503 recovery; the serving-engine steal list (KVU-2/5/6/1c filed, paged KV and kernel-side single-slot eviction not stolen); promotion gate strict green on `fix/promotion-gate-red-20260924` @ `d7ab368e` via operator option A, only runtime attestation left (KVU-4a) — see the top section); earlier 2026-09-23 note: (later: K4 — llama.cpp clamps `n_ubatch` to `n_batch`, so the frontdoor's `-ub 8192` with no `-b` was silently inert at the 2048 default; the config now declares the true effective value); earlier: 2026-09-23 (wrap-up compile: the 2026-09-22 lineup cutover — a one-file operator patch needed eight more hand-edited files to go live, and what is missing is a lineup-change surface checklist, not the compile order; MI210 VRAM headroom MEASURED over six verified cycles — no fragmentation, 0.016 GiB transient, 0.91 GiB free vs 3.15 predicted, so n_ctx 196608 stands; retired weights (~544 GiB) blocked until seven `*_local` rows are deprecated; `_LEGACY_SERVER_URL_FALLBACKS` still names the retired `:8072` fleet (SSU-F8); the restated-derivation rule); 2026-09-23 (main-kernel wrap-up: the served process does not run its own recipe — `recipe.env` and `recipe.threads` are declared in the registry and read by NOBODY; plus the MI210 27B VRAM decomposition read from the kernel, confirming `full_attention_interval` KV sizing in the server’s own words); 2026-09-22 (incremental: v10 store cutover + freeze (ffc1bac82, build 10303), derived-layer regen required on promotion; GLM-5.3-Flash retired → DeepSeek-V4.1-Flash (deepseek41, no runtime yet; INF-77); reviewer gates re-blocked on the V4.1 port); earlier: 2026-09-17 (incremental: MTP n-max 8 grid below n-max 4 at np≥2 (observation, ABA required); lineup-port contention waiver; enumerate_feasible warn-only; stack_priors fulls restored; K-MEM-1 scorer-v2 0.5684; J14 dispatcher deleted; 35B np=1 112.676 is a 6-run median; SQLite archive never existed); earlier: 2026-09-14: an enrolled production alias is a SERVING RECIPE, not a model handle — `architect_general@8083` serves native MTP at np=2 while the historical GPU research gate for the same family was DFlash2 at np=4, so a name match silently swaps drafter, concurrency and gate protocol; resolve the workflow from the campaign's retained configuration. Earlier: 2026-09-09: GLM core validated but admission held on CPU performance; AutoKernel seed complete. Earlier: 2026-09-08 (evening): a SECOND headline model on the same champion binary — Qwen3.6-35B-A3B-MTP-Q8_0 at **112.68 tok/s single user / 310.96 tok/s aggregate at 16 slots**, residency proven 24/24 — and the curve is **NOT saturated** there (+15.98% on the last step, 41.4 of 64 GiB VRAM), so 310.96 is the highest measured point and never a maximum; the two models take **different operating points for structural reasons** (dense 27B turns over at 4→8 → np=4; MoE 35B still climbing at 16); and the 35B's np=1 dispersion is 2.70% and did NOT tighten when n doubled; earlier: 2026-09-08 (pm): the champion serving ceiling measured with residency proven on every launch — 79.25 tok/s single user, 179.12 aggregate at np=8, and np=4 is the operating point at 93.7% of peak aggregate for ~42 tok/s per user; aggregate throughput saturates well before the slot count, and between-launch dispersion widens 7.6x from np=1 to np=4; R23-60 landed residency sampling on the serving path, which previously proved none; earlier: 2026-09-08 (Qwen3.8-Flash-Next-FP8 is NO LONGER ON DISK — the 08-28 rm-rf deleted it after the 08-27 verification, INF-63 is BLOCKED on a ~185 GB disk-gated re-acquisition, and the Qwen fleet census (gated shared expert in qwen35moe/qwen4exp/qwen3next) opens the offload question; plus the HIP offload-mode external measurement; earlier 2026-08-27 note: official Qwen3.8-Flash-Next-FP8 artifact acquired and integrity-verified; future research evaluation filed as INF-63; DeepSeek V4 Flash local testing retired); previously 2026-08-25 (ROUTE-A1 and NUMA P0-1 closure) and 2026-08-23 (Qwen3.8-27B live swap, DFlash2 experimental posture, cold-start/slot-path findings)
**Sources**: (+ sweep 2 sources, see its Source References) 157 native document references (source review 2026-10-07)


## Recurrent-depth warm starts on Huginn

FlyingStart learns the initial latent state for a token from the preceding token’s exit state and the current token’s prelude. On pooled Huginn math tasks the authors observed 40.1 layers per token versus 46.8 at one stopping threshold. Their 18% continuous-depth batching gain used replayed exit trajectories. Adaptive serving at the same threshold gained 4–5%. Finite-depth accuracy still needs measurement. The local monitor activates when a qualified recurrent-depth model exposes both initialization and adaptive exit. [FlyingStart review, intake-3019#record](../research/deep-dives/intake-nov27-kernel-systems/intake-3019.md) · [Approved condition](../research/deep-dives/intake-nov27-kernel-systems/stage3-plan.md) · [Source digest](../research/deep-dives/intake-digests/2026-11-27-ids-3006-3024.md).

## November 27, 2026 — recovering time on the A3B serving path

The W66 trace reconciled 140 C22 requests. OFF 56 spent 138.24 s in prefill with 107,912 fresh prompt tokens. Its prefill overlapped ON 28, which spent 164.59 s decoding 1,029 tokens. Those requests expose different sources of delay. An isolated GPU replay with matched slot history is needed to estimate how much of either delay is recoverable. [Trace and receipt breakdown](../docs/reports/autopilot-w66-trace.md).

In two reversed synthetic CPU pairs, retaining prior reasoning increased prefix reuse from 282 to 9,839 tokens and saved 5.65–9.14 s on the target. Both renderings produced the requested READY response. The treatment changes model input, so quality on real tool tasks remains an independent endpoint. [CPU prefix trial](../docs/reports/autopilot-w66-cpu-prefix-q012.md).

The next authorized MI210 comparison replays each of four archived requests alone and under overlapping peer load. Matched prefix history makes the result actionable. If only peer overlap reproduces the loss, investigate admission or batch scheduling. If slow decode persists in isolation against a matched reference, profile the kernel and recipe. If repeat variation dominates, retain the inconclusive result. [Paired replay plan](../docs/reports/autopilot-w66-replay-plan.md) · [Kernel evidence behind the priority](../progress/2026-11/2026-11-27-intake-kernel-systems.md#kernel-priorities-after-local-measurements).

## Compiled Update — 2026-11-07 (operator wiki sweep, main-inf22): rowflow friction pass-4, job_fence, and job-side lessons

- **Keeper friction pass-4** (emergency deploy, 2026-11-06): 88% of dry-run FAILs and smoke alerts carried no information. Fixes: a precondition refusal parks the row once (retry only on launcher/manifest change or `rowflow.py unpark`); a row already complete is never reported `rc=14 launcher pid dead`; GPU-token grants are judged idle by own KFD clients plus device busy %, not CPU % (43/72 idle flags had been false). GPU grant ordering is applied at grant time.
- **job_fence** (`27d2c704e`): the fence now creates/removes inside output dirs, accepts a `max_file_mib` override, and diagnoses EACCES/SIGXFSZ — it had blocked the GDN-SHARE-1 MI210 row.
- **Job-side lessons** (in `docs/guides/agent-workflows/compute-fillers.md`): `run_direct` counts as a foreign KFD user and stalls the keeper; GPU smoke rows must hold own-PID VRAM ≥40 s; derive taskset CPUs from the granted affinity; set CPU-backend thread counts explicitly (ggml oversubscribed to 192 threads under taskset); no shared STOP file across sibling rows; row ranks live in `spec.json`/`unpublished.json`.
- **KVU-16g**: the prefill-budget overshoot came from a mean-centring controller against a 32-row cost staircase; fix `--prefill-budget-align 32 --prefill-budget-tail-k 1.0`. Operator chose 256/900 (KVU-16g-5).
- **Edit hygiene**: `sed -i "${L}a ..."` with an empty `L` appends after every line (1f677fd05 injected one line after all 1,878 lines of `long-context-program.md`; repaired in `c19a8e33c`). Use edits that assert exactly one match.

### Source References (2026-11-07 main-inf22 sweep)
- `progress/2026-11/2026-11-06-rowflow-friction-pass4.md`, `progress/2026-11/2026-11-05-inf22.md`, `progress/2026-11/2026-11-06-main-inf22.md`, `docs/guides/agent-workflows/compute-fillers.md`

## Compiled Update — 2026-11-04 (operator wiki sweep, main-inf22): PF1 control drift is a covariate not a fix, SRPF's M4 fold items are declined, and YARN E1 memory closes under the 55 GiB criterion

**Confidence: verified** for filings; PF1 and P12 remain open.

- **PF1 (MI210 vs CPU prefill crossover).** r2 stopped at the disk floor after 2/3 blocks with A1-disabled/A0 controls 0.8975/0.8820/0.8597/0.9004 at L384/448/512/768, failing the 0.90-1.10 guard at three lengths; A0 throughput fell from ~229-248 to ~207 tok/s between blocks while controls stayed ~193-202. r3 passed (48/48 units, medians 0.9349/0.9291/0.9258/0.9853, CPU placement 25% per node); a separate CPU-only A0 diagnostic (15/15 cells) saw spreads of 1.5-6%, so the earlier 9-17% drift did not recur at that size. Cause stays confounded; GPU skew is recorded as a covariate. r5 stopped on the disk floor at 36/48 (control 0.87455 at L256); r6 is the canonical retry.
- **P12.** C1 np1/2/4 placement passed (aggregate decode 84.235/89.930/84.585 tok/s). A request-overlapping `/slots` busy witness is still absent: r1 failed, r2 was refused by a clean-runtime check that found another llama server, and the operator declined P12-NEXT-4 here because the E5 Stage-B remeasure is owned by the NUMA program.
- **M4/SRPF items declined (operator, same day).** The plan measured decode, which SRPF cannot move; the default-OFF fold needs no A/B, and greedy token identity is unsound under batching. The fold spec was also reopened: plan-r4 dispatched generic `fold_entry.py` rather than native entries, its seal omitted imported runtime modules, and GPU V2 requires candidate-only `--prefill-contend-cap 512` that a shared role argument cannot supply. The Q38 t48-vs-t96 recipe row failed pre-inference (r4 rc1: missing `captures/` parent) and is recut as r5. An order-sensitivity root-cause task was declined with the same reasoning.
- **YARN-E1-MEM closed.** A single-server A1 chain 128k to 240k to 400k to 500k peaked at 47.632 GiB own-PID KFD, under the 55 GiB criterion; static A1-A0 KV sizing is ~10.5 GiB and no +15 GiB overshoot or W effect reproduced.
- **Cross-cutting.** Many rows ended `rc75 disk-floor` one second after grant against the 150 GiB floor; each is INCONCLUSIVE and the floor was held, not relaxed.

Sources: [window-2 MI210 progress](../progress/2026-11/2026-11-04-handoff-fable5-window2-findings-05c-mi210-lever.md) · [GPU tie-in progress](../progress/2026-11/2026-11-04-handoff-gpu-serving-tie-in.md) · [MI210 serving program](../handoffs/completed/mi210-serving-program.md) · [engineering-hygiene backlog](../handoffs/active/engineering-hygiene-backlog.md)

## Compiled Update — 2026-11-04 (operator wiki sweep, INF-22 main): np16 halves lose, the PF1 crossover is bracketed, and the M4 decode A/B measured the wrong mechanism

- **P1-2 head-to-head (indicative).** C1 np8 79.2 / np16 83.9 tok/s, C1b np8 74.7. The cross-day C1b np16 reading (99.2, 11-03) is WITHDRAWN: same-session np16 gave C1 87.5 vs C1b 60.5, so the halves lose at np16. A cross-day comparison cannot carry that claim; only the same-session one can.
- **PF1 crossover bracketed.** A2 (MI210 prefill) crosses CPU in (256,512] tokens, A1 in (512,1024]. Closed at bracket precision; a finer PF1-EXPAND-2 was dropped because no decision depends on the extra precision.
- **M4 GPU A/A noise.** n=5 mean 0.968, SD 0.025, second arm ~3 % slow: the order effect that the ABBA launch order exists to cancel. The signed fold rule (GPU fail 0.950, CPU fail 0.940, greedy token identity) was then superseded: SRPF (`--prefill-order srpf`) is default-OFF and cannot move decode, so a decode A/B tested the wrong mechanism. V11-121 stays IN, default OFF; enabling it is the separate M4-SRPF-ENABLE box. Lesson: match the mechanism to the metric before building a gate.
- **Sufficiency closures.** The q8_1 requant kill L2 "30.5 %" was one probe cell (3.37 % whole-model, already cached; both figures **unsourced (no surviving packet)** — they trace to the 2026-07-04 kernel-thread `a8afd338` rocprofv2 profile quoted in `rocm-kernel-authoring.md`, whose raw output was not kept); the wide-cache knob is unmeasured on `experimental/q81-requant-cache-20261104`. Q38-T7a (DFlash2 already measured), Q38-T10.1r (flag already live) and GPS-PIN-1b (applies at next stack bring-up) needed no new work.
- **rowflow allocator.** A lower-ranked row no longer receives regions a better-ranked row is waiting for (`aacbd45b7`, live).

Sources: [INF-22 main progress](../progress/2026-11/2026-11-04-inf22.md) · [MI210 program](../handoffs/completed/mi210-serving-program.md)

## Compiled Update — 2026-11-03 (evening): INF-22 results, t48 recipe bundle, v11 bench tooling

**Confidence: verified** (run artifacts cited in the handoff; the t48 bundle is an operator decision, not a measurement).

- **MI210 beats CPU prefill at 2k and 8k** (PF1-EXP04 r6, 24/24 valid units, busy fraction 0.865): prefill median tok/s at L=2048/8192 was A0 CPU 228/210, A1-disabled control 221/207, A1 op-offload 479/465 (2.1-2.2x), A2 `-ngl 99 -ncmoe 48` 513/492 (2.3x). The control matching CPU shows the gain is the offload, not the binary; the crossover is below 2048 tokens, so PF1-EXPAND sweeps 128-2048.
- **The t96 image lead did not replicate**: 4 alternating pairs, baseline C5 faster in every pair (prefill medians 174.6 vs 155.9, decode 48.0 vs 46.2); the earlier +15 % (n=3) is killed and the t48-over-t96 conclusion stands.
- **t48 recipe bundle is indexed to the MODEL, not a role**: the Qwen3.8-Flash-Next UD-IQ4_XS CPU server runs threads 96 -> 48 plus the recipe env keys, wherever it is bound (operator 2026-11-03); presence gate reads the compiled launch argv, never prose.
- **Batched decode saturates near 83 tok/s** (indicative E5 stage B, qwen36_q8_0, full-machine interleave, np1..np16: 85.6/91.6/83.0/79.0/83.2); the C1b two-instance halves result (30.7 -> 66.7) is confounded by placement. Era registration (binary_version 10420) is required before any E5 cell is decision-grade.
- **YaRN E1 KFD memory is flat**: own-PID KFD is identical between E1 and W images (W-E1 = 0.0) and flat across prefill stages (A0 37.13 GiB, A1 47.63 GiB at 500k), so the +15 GiB overshoot is not prefill growth; the box was reopened pending one unbroken 128k -> 500k chain (YARN-E1-MEM-CHAIN).
- **A/A np4 control**: aggregate 136.73 vs 131.22 tok/s, A2/A1 = 0.960 (descriptive).
- **Load-time tooling**: llama-bench now takes `--load-threads` (V11-120, champion branch `experimental/llama-bench-load-threads-20261103` @ `181483cfc`, pending fold into the v11 candidate) so bench loads match llama-server; champion kernels only, load threads set to the claimed cores.

Sources: [mi210-serving-program](../handoffs/completed/mi210-serving-program.md) · [v11 manifest](../docs/reference/kernel-manifests/llama-v11-manifest.md) · [INF-22 unblock progress](../progress/2026-11/2026-11-03-inf22-unblock.md)

## Compiled Update — 2026-11-03: the EG2 embedder swap is folded into the v11 promotion

Operator decision 2026-11-02: UFH-12-PROD-ADOPT (EmbeddingGemma 2 at 256 dims, BF16 weights) ships with the v11 kernel promotion, with no exception and no separate swap. The promotion carries a presence gate (`strings libllama.so | grep -c gemma-embedding2` >= 1 on both CPU and GPU candidate builds; production v10 does not define the architecture, so a kernel rollback forces the pool and store rollback in the same step), five stack-change items applied together (embedders 8090-8095 recipe, pool policy, truncate dim, registry block, live store migration with its own rollback script), and a consumer-migration gate: the freeze is refused until each BGE-1024 consumer R1-R5 is MIGRATED or RETIRED. R1 (IRT scorer) already FAILED its held-out check on EG2-256 (difficulty Spearman 0.145 vs 0.175). Nothing has been applied. Sources: [v11 manifest](../docs/reference/kernel-manifests/llama-v11-manifest.md), [adoption package](../docs/design/eg2-embedder-adoption-stack-change-package.md).

## Compiled Update — 2026-11-02: cache prediction and placement evidence

The retained KVU-16a load-only sample peaked at 47.812553 GiB own-process GPU memory, of which the target KV allocation was 12.75 GiB. The recorded launch omitted `--no-cache-idle-slots` while the inspected registry configured idle-slot caching off, and the 19 samples did not establish a continuous peak. The load result therefore cannot substitute for an argv-matched serving-runtime peak or support changing the capacity scalar. Sources: [load reconciliation](../progress/evidence/kvu16a-load-result-20261102/RECONCILIATION.md), [RTG-57 progress](../progress/2026-11/2026-11-02-rtg57-readiness-audit.md), [placement readiness](../docs/design/gpu-serving-e5-placement-readiness.md).


A prefix-index prediction is a placement hint; fresh, reconciled idle-slot residency is stronger but still does not guarantee reuse. Actual cached-token counts arrive after dispatch. Placement results need runtime affinity and memory-policy evidence: a `decision_grade` boolean alone does not establish compliance, and the A7 manifest count is inventory rather than a count of validated placement arms. Sources: [routing preparation](../docs/design/decision-aware-routing-preparation-20261102.md), [placement readiness](../docs/design/gpu-serving-e5-placement-readiness.md), [placement arm preparation](../docs/design/gpu-serving-e5-a0-a4-preparation.md).

## Compiled Update — 2026-11-02: M4 fold preparation and evidence boundaries

The M4 comparison now has an audited execution route against C5 and its M4 recut. Its earlier mechanism results do not establish the full fold: the GPU A/A and CPU recipe comparison remain pending, and the vision roles require image-bearing requests. A real-device first-unit qualification established that the A/A launcher can load, capture own-process GPU residency, stop and drain its owned processes; it is qualification evidence, not a throughput or quality result.

The CPU preparation binds aliases to their physical server recipes and distinguishes the allocated server context from prompt depth. The current configured Flash-Next recipe and the previously documented champion recipe differ, so neither has yet been established as the best current recipe. Prospective GPU and CPU measurements require source-bound records and the existing belief grading path; no new grading rule or retroactive measurement warrant is implied.

### Source References (2026-11-02 M4 preparation)

- [GPU serving tie-in handoff](../handoffs/completed/mi210-serving-program.md)
- [M4 execution-readiness audit and plan](../docs/design/inf22-m4-execution-readiness-20261102/README.md)
- [M4 progress and qualification record](../progress/2026-11/2026-11-02-inf22-m4-readiness.md)
- [Prospective GPU provenance contract](../artifacts/engineering/m4-gpu-provenance-20261101/CONTRACT.md)

## Compiled Update — 2026-11-01 (PB-QCOST confirm-q)

PB-QCOST's confirm-q diagnostic completed all three phases. The q-axis passed and the run was graded UNCONTENDED, but the confirm fit failed its 10% held-out MAPE limit: 8.98% at n=1 and 11.56% at n=4. The filed diagnostic is negative and does not approve budget adoption. The run result reports completion and cleanup, while the row's rc75 reflected a completion checker that omitted the `FAIL_MAPE` terminal label. This is distinct from the earlier r2 deadline failure, which did not run the measurement. Sources: [GPU serving handoff](../handoffs/completed/mi210-serving-program.md), [session filing](../progress/2026-11/2026-11-01-codex-gen.md), [completion-source review](../artifacts/codex-gen/pbqcost-completion-source-20261101/README.md), and [earlier r2 failure record](../artifacts/compute/pbqcost-confirm-q-r2-20261101.md).

## Compiled Update — 2026-11-01 (intake backfill, IDs ≤2060)

Verified research-intake findings (dive-verified entries not previously compiled into the wiki). Each bullet carries its anchored claim or `#record` citation; EPYC relevance is stated per entry.

- **llmfit hardware right-sizing** (intake-119#01) TUI that scores models on quality/speed/fit/context, with MoE detection, dynamic quant selection and llama.cpp/Ollama provider support. Worth investigating as a fit estimator for the EPYC + MI210 lineup.
- **SGLang** (intake-461#03) Serving engine with RadixAttention prefix caching, zero-overhead CPU scheduler and compressed-FSM structured output (~3x faster JSON decoding). Worth investigating for prefix-cache and structured-output ideas applicable to llama.cpp.
- **TensorRT-LLM** (intake-463#05) NVIDIA CUDA kernel library with Wide-EP, disaggregated prefill/decode and in-flight batching. Worth investigating for scheduling ideas only; CUDA/NVLink-bound, no gfx90a path.
- **Recirculation** (intake-1260#record) Training-free inference-time modification that recurs in both depth and input-step; gains on Gemma 2nd and 4th generations are as pronounced as on Gemma3, and the adaptive variant depends heavily on the fine-tuning dataset. Dive overturned the claim that Gemma4 was untested; no llama.cpp path yet.
- **Training-Free Looped Transformers** (intake-1269#00) Genuinely weight-free but not search-free: a contiguous mid-stack window of ~4 layers is looped, and naive looping fails while damped variants (EMA, Euler) work, selected by a per-cell search. Stage-1 filing verified; costs extra compute per token on the CPU.
- **Inner Loop Inference** (intake-1271#record) Training- and weight-free looping of a contiguous mid-stack block range, with an architecture-dependent thesis (pre-norm models respond unreliably, Gemma-2 pre+post norm partially responds). Settles who was first in this method class; verified from released code.
- **Parallel Constrained Decision Engine (prefill once, candidate-logit scoring)** (intake-1463#01) One prefix prefill is cached and per-field suffixes are scored in a single batched M-wide forward pass with the KV cache physically replicated (intake-1463#01), reading full-vocab logits and softmaxing over candidate token IDs only. Corrections: sequential_forward_passes=1 is a hardcoded constant, not measured; is_valid_json/schema_match are reported constants (intake-1463#07); collision handling exists only in the MLX engine. A pattern for structured-choice routing on llama.cpp slots with prompt cache.
- **cuda-exl3 issue #6: sm_12x vLLM stack findings** (intake-1545#01) Stack-level (not plugin) issue relaying a dual-Spark report of KDA recurrent-state races on SM12x and an uninitialized-pool-id partial-write mechanism (intake-1545#01), with Triton specialization framed as compile jitter. Narrowed: the author's PDL A/B was unfinished and decisive third-party sources were unavailable. NVIDIA-only; mostly a caution for serving-stack correctness claims.
- **vLLM quantization compatibility and plugin contract** (intake-1548#00) The pinned matrix lists Marlin on Turing/Ampere/Ada/Hopper with no AMD GPU or CPU support (intake-1548#00), and AWQ on Hopper and x86 CPU but not AMD (intake-1548#01). vLLM offers an out-of-tree quantization registration for linear and fused MoE layers (intake-1548#02). On MI210 these formats are unavailable in vLLM; the llama.cpp stack remains the path.
- **GLM-5.3 Flash EXL3 on GB10** (intake-1726#00) ~164-GiB uniform-K4 MCG EXL3 checkpoint served on 2-4 GB10 nodes with FP8 MLA KV and DFlash2; reports 62.9 tok/s at c1 and 146.5 aggregate at c4 (intake-1726#01). Large-MoE serving reference; custom SM121 kernels are not portable.
- **GLM-5.3-Flash EXL3 vs NVFP4 on GB10** (intake-1738#01) EXL3/TR3 4bpw with DFlash2 k=7 and FP8 KV on two GB10 at TP2: prose c1 18.8 vs 19.1 tok/s (NVFP4 vs EXL3), NVFP4 faster on code c1 (52.2 vs 48.6); cached replay reattributed away from prefill. NVIDIA-only comparison.
- **GLM-5.3-Flash EXL3 production recipe** (intake-1739#01) Two-GB10 TP2 EXL3 K4 4bpw with DFlash2 k7 and FP8 KV reports single-stream median 64.74 tok/s (runs 63.38-65.14), c12 about 310-314; correction reattributed the lane from 1M stock to 640K runtime-transplanted serving. Structured-receipt pattern.
- **SGLang DGX Spark DFlash2 field thread** (intake-1742#00) Single-GB10 NVFP4+DFlash2 field report gives 135-148 aggregate tok/s at c8 and 258 at c32; evidence narrowed to a user attestation, and PR 35825 remeasure later marked the cell verified at mem-fraction 0.80. Field report, not independent replication.
- **Qwen3.8 vLLM SM121 package** (intake-1743#01) Most of the stock-nightly speculation gap is attributed to an SM121 FP4 GEMM tune: AR 11.35 vs independent 11.30, MTP 27.8-28.1 tok/s for the tuned image. Reminder that a spec-decode gap can be a kernel-tune artifact.
- **SGLang PR 35825 serving-grid remeasurement** (intake-1747#01) Docs/config-only PR pinning Qwen3.8 to one DFlash2 image; on DGX Spark 15/48 cells were killed by earlyoom at mem-fraction 0.85 and all 48 serve at 0.80 (ISL 8192, OSL 1024, c1). Echoes our earlyoom/memory-headroom discipline.
- **Canada Quant vLLM GLM-5.3 SM121 package** (intake-1777#01) Two-DGX-Spark W4A16 plus DFlash2 stack with two serving-critical patches guarded by SHA256 and boot-log gates (TP2/EP, FP8 KV, K=7); missing mask embedding is a refusal condition. Reproducible-package pattern; CUDA-only.
- **SparkInfer Blackwell engine** (intake-1779#00) Native C++/CUDA Blackwell runtime exposing DSpark for a restricted single-request greedy path; publishes both format-mismatched and same-weight comparisons, and its own NVFP4-vs-llama.cpp GGUF row is explicitly not same weights. Competitor reference for llama.cpp comparisons.
- **Qwen3.8-Flash-Next on two DGX Sparks recipe** (intake-1937#00) Headline 93.2 tok/s average (176.8 peak, best 10-s window) at c=1 thinking-on, with no raw logs in repo. The 1,008 tok/s at 64 streams is the best prompt class (TypeScript code); mixed is 968.4 and long prose 699.5 (intake-1937#01). Default checkpoint routes 5 of 512 experts, not the original 10 (intake-1937#02); MTP K=7 gives ~5.1 accepted tokens per step on code (intake-1937#03).
- **Q38FN-Int4-FAST single-Spark kit** (intake-1940#00) README claims 70-75 tok/s; MTP draft head runs top-10 experts while the target stays top-5 (intake-1940#03). Acceptance 75% overall at temp 0.5 (85% code, 63% prose) (intake-1940#01); an MTP stale-row bug at 3,5,6,7 concurrent requests slowed one request 3-5x (intake-1940#02). Quality numbers contradict the HF card (intake-1940#record).
- **b12x RoCE one-shot all-reduce** (intake-1946#00) 4-node GB10 bf16 all-reduce 8 KB: 52.6 vs 16.8 us (3.1x) NCCL vs graph replay, 48 KB: 65.5 vs 23.6 us. vLLM serving saves ~3-4 ms/step at c=1 (62-64 vs 65-66 ms) (intake-1946#02). Correction: no 2-node numbers in the doc (intake-1946#03 narrowed); 2 MB size cap (intake-1946#05). NVIDIA-only, not for MI210.
- **eugr spark-vllm-docker** (intake-1947#00) Dual-Spark Q38FN recipe: TP=2 over RoCE, MTP 4 tokens, max_num_seqs 16, fp8 KV, 262144 ctx. Repo publishes no tok/s for Qwen3.8-Flash-Next (intake-1947#02); example direct-link capture ib_write_bw 111.72 Gb/s peak, latency 1.47 us (intake-1947#03).
- **Forum: Q38FN on 1/2/4 Sparks** (intake-1948#00) 2x Spark TP2 median 53.7 tok/s; the 64 headline is a count-to-100 peak (intake-1948#01). 1 Spark median 43.9 after staged-gather and 65,536-id MTP head (intake-1948#02); 4-Spark TP4+EP is slower (median 40.5) than 2 Sparks single-stream (intake-1948#03). No post gives bytes/token reasoning (intake-1948#record).
- **vLLM on DGX Spark (Inferact)** (intake-1954#00) Nemotron-3-Super-120B-A12B-NVFP4 decodes 22.7-23.7 tok/s across five scenarios with speculative decoding disabled (intake-1954#01). Guidance: keep max-num-seqs ~4 because above four decode streams the bandwidth tax can outweigh batching (intake-1954#02); NVFP4 MoE with ~10-15B active is the sweet spot (intake-1954#03).
- **TensorFold recipe one Spark** (intake-1959#00) README reports 63.6 tok/s prose and 96.9 code, but the repo's own docs/v061.md measures 52.0 chat and 63.7 code (intake-1959#01), so headlines run ~22-52% above own docs. MTP: serial draft:false 35.4 tok/s vs 56.0 drafted, yield 2.05-2.23 (intake-1959#02); draft vocab restricted to 79,591 tokens (intake-1959#03). No achieved GB/s anywhere (intake-1959#record).
- **vLLM AMD install docs** (intake-1960#00) ROCm section lists MI200s (gfx90a), MI300, MI350 and requires ROCm >= 6.3. Multi-arch build line `PYTORCH_ROCM_ARCH="gfx90a;gfx942"` exists (intake-1960#01). Our ROCm 6.2 userspace does not meet the stated minimum; Qwen3.8-Flash-Next support on it is unstated (intake-1960#record).
- **SGLang AMD page** (intake-1961#00) Only gfx90a-family text is that petit_nvfp4 enables NVFP4 on MI250/MI300X via Petit; tuning guides are MI300X. No gfx90a/MI210/CDNA2 text found, so SGLang MI210 support is not established (intake-1961#record).

## Compiled Update — 2026-10-28 (workspace-58 wrap): M4 recut passes same-window C2 control; CPU quarter timings are indicative only

- **M4 recut `bc441f1a2` (7-file recut on C5 `c72ec82f5`) builds clean**: CPU rc0 (118 ELFs, linkage OK) and HIP rc0 (119 ELFs, linkage OK, rocWMMA ON); `--prefill-order`, `LLAMA_ARG_PREFILL_ORDER` and `--prefill-contend-cap` are present in the binary strings and `test-server-prefill-order` ran 1/1. M4 GPU load v2 PASS (all 3 GPU roles load with `--spec-draft-n-max 7`, the translation of removed `--draft-max`) is load-only, no speed or correctness claim.
- **M4.2b-C2-RECUT (native audit 2026-10-28)**: four fresh loads C5/M4/C5/M4, all 48 planned rows valid, geometric mean P=1.000852875, adjacent-pair ratios 1.000534/1.001921/1.000105, inside the predeclared [0.9, 1.1] band; each load proved linkage, graphs ON, own-PID VRAM 46.606 GiB (peak 47.357 GiB), verified teardown.
- **CPU quarter timings (indicative only, 22-thread CPU diagnostics, higher tok/s better)**: architect q2 C5 37.958 vs M4 38.146 tok/s (ratio 1.00496, pass; one candidate sample at 34.82); coder Qwen3.8-27B-Q8_0 q0 median C5 3.6541 vs C5+M4 4.2106 (ratio 1.1523, pass; the served coder role is GPU, so this is not the serving path).
- **Still open**: GPU quality (`architect_critic` paired row), OFF identity and PB-HOL packets are prepared and unarmed; M4 stays incomplete and OFF unmeasured. Preparation (manifest hashes, fixtures) is not a measurement.

### Source References (2026-10-28 workspace-58 wrap)

- [handoffs/completed/mi210-serving-program.md](../handoffs/completed/mi210-serving-program.md) — M4 recut, C2, quarter timings, preparation ticks
- [progress/2026-10/2026-10-28-refactor-m4-c2-native-audit.md](../progress/2026-10/2026-10-28-refactor-m4-c2-native-audit.md) — same-window C2 audit
- [progress/2026-10/2026-10-28-m4-cpu-fold-topology.md](../progress/2026-10/2026-10-28-m4-cpu-fold-topology.md) — M4 fold topology

## Compiled Update — 2026-10-24 (wrap-up sweep 26, operator /wrap-up evening): request-local prompt and output token usage is exact only when the server reports it

**Confidence: verified** (focused suites); no live or historical backfill.

- **Why the legacy counters cannot carry cost.** `tokens_generated` / `tokens_used` are shared or approximate: some backends derive them from text or chunk lengths and shared state is reset or interleaved across requests; `LLMPrimitives` held one mutable prompt counter that API init reset on shared instances.
- **Prompt (S4-T2.PROMPT).** A request-context accumulator carries finalized structured-chat usage to `ChatResponse.prompt_tokens` (null when unavailable) and into `RoleResult.prompt_tokens`; an input-formalizer run forces null because its `llama-cli` subprocess reports no exact count. Focused run 24 passed on pin 6e6d85ad (an earlier pin failed 6 of 24 on an unconfigured mock and a missing `tokens_used` copy).
- **Output (S4-T2.OUTPUT).** `InferenceResult.output_tokens_reported` is taken only from native `/completion`, chat `usage.completion_tokens` and terminal stream-count sites, never from text estimates; interrupted, failed, missing-terminal, pending or unmetered generation (formalization, text-only WorkerPool) makes the request aggregate unknown, while an explicit native zero is valid. Reasoning and tool-call output count if the server includes them; tool-return text and embeddings do not. Focused run 31 passed on pin 50fcf0f9.
- **Limit.** Neither field is a full-cost or paired-delta claim; legacy counters and scoring gates are unchanged.

Sources: [request_prompt_usage](../progress/2026-10/2026-10-24-request_prompt_usage.md) · [request_output_usage](../progress/2026-10/2026-10-24-request_output_usage.md) · [vidya-belief-substrate-program](../handoffs/active/vidya-belief-substrate-program.md) · [2026-10-24 workspace-58 progress](../progress/2026-10/2026-10-24-workspace-58.md)

## Compiled Update — 2026-10-24 (wrap-up sweep 25, workspace-58 convergence delta): M4.2 PASSES on a same-window paired C2

**Confidence: verified** (VERDICT.json with predeclared amendment).

- **M4.2b `PASS`, so M4.2 is PASS overall (C1 AND C2 AND C3).** M4.2a's cross-day band failure (25.227x) is attributed to band and window drift. The paired same-window ABAB run (champion vs candidate-off, 4 valid loads, no drift-flagged pair) gives pooled P = 0.9984 and C2 about 22.01-22.05, inside the 19.845-24.255 band; the champion's own C2 is also in band. The production gate is a separate, still-open step (re-cut on the current champion first); M4 stays open.

Sources: [gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md) (M4.2, M4.2b) · [2026-10-24 workspace-58 progress](../progress/2026-10/2026-10-24-workspace-58.md)

## Compiled Update — 2026-10-24 (wrap-up sweep 22, 3c4ca599 delta): the cache-idle-slots penalty is restore transfer count, GPU-ZOS-2 gets a knob instead of async lag, and M4.2a fails against a cross-day band

**Confidence: verified** (run records and predeclared rules in the cited sources).

- **UFH14-LB7 / LB7.1 closed without a rule attribution.** The ON-arm stall sits before prompt evaluation; the instrumented replay (6/6 sessions, rc 0) read `NOT_REPRODUCED` (ON median gaps 32.7 / 15.9 / 16.0 s against about 1 s OFF; `PROBE_PERTURBATION` flagged because 16.0 s is outside 0.5x-2x of LB7's 42.7 s). Report-only, 98.7-100% of the ON cost is target-state restore transfers: about 20.2 M transfers of about 1.5 KB at about 22 us each (0.06 GiB/s effective against a 23.2 GiB/s H2D reference), `TRANSFER_COUNT_BOUND`; draft bytes are 4.0% of the ON copy bytes. The only lever is a run-coalesced `state_read_data` restore, filed only for an OWNER/SHARED verdict; `--no-cache-idle-slots` stays live on :8083.
- **B4j.1 amendment (informational, no new signature).** Re-verified by source read: at the default similarity 0.1 an explicit-`id_slot` victim IS saved; it is overwritten unsaved only with `--slot-prompt-similarity 0` or when the new prompt keeps >= 50% of the victim's tokens. Pool-full with four idle contexts and the flag OFF: decode-time `try_clear_idle_slots` evicts idle slots one per retry in slot order (not LRU), with no RAM save, then halves `n_batch`; nothing refuses at this layer. The code is byte-identical at the champion and production v10.
- **UFH14-LB6.2 sites wrapped.** Five more call sites (scout_stage chat stream and prefill_trunk, vl_describe, research synthesis, `LlamaServerBackend.infer_stream`) now record via `record_http_call` (orch `efe37dbb`, gitnexus impact LOW); not live until the shared orch clone fast-forwards and the API reloads. Live proof is impossible while the production stack is down: no `serving_calls`, `parse_events` or dispatch records exist after the 10-23 reload, so the 14-day parse-event window counts from the first post-reload event.
- **GPU-ZOS-2: true one-step lag does not fit the np4 DFlash2 shape.** Every row of step k+1 starts with the token sampled when step k's drafts are verified, and the drafter needs it too; deferring response work is worth about 0.01% of a step (spec-OFF post_decode is 99.5% sampling). Ceiling: post_decode 5.17 ms of a 139.6 ms step = 3.71% (<= +3.85% tok/s), INDICATIVE. The design instead ships one default-off knob `LLAMA_ZOS2` with three gated tokens (`lazy-save`, `greedy-fast`, `overlap-process`); the .1 branch `experimental/gpu-zos-2-one-step-lag-20261024` @ `6af3192c7` passes `test-sampling-greedy-fast` 1296/1296. Production traffic never sends temperature 0 (registry 0.1-0.2, always top_k 40 / top_p 0.95 / repeat_penalty 1.1), so `greedy-fast` never engages there. Builds (.2) and the gate run (.3, >= 75 min exclusive MI210) are pending. Per intake-2116#record and intake-2126#record.
- **M4.2a (SRPF + PB-HOL) returned FAIL on C2.** Under the amended validity predicate (a rep is valid if the long is still in flight when the short is sent) C1 and C3 PASS, but the off-path B/A median is 25.227x against the 19.845-24.255 band from PB-HOL-1's 22.05x; the off path is code-equivalent and the C-solo control drifted (282 to 885 ms) during the phase. M4.2b replaces the cross-day band with a same-window champion control. PB-QCOST-1 confirm (armed) stays INDICATIVE.

Sources: [agentic-serving-harness-fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes), [gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md), [gpu-zos-2 design](../docs/design/gpu-zos-2-one-step-lag-design-20261024.md), [progress workspace-f8](../progress/2026-10/2026-10-24-workspace-f8.md), [within-role-placement-state-machine](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine)

## Compiled Update — 2026-10-24 (wrap-up sweep 21, workspace-58 delta): the prefill-budget enable is a draft package; compute-calendar defects

- **KVU-16g-2 package (draft, not a deploy).** Enabling `--prefill-budget-decoding N` and `--prefill-budget-target-ms MS` on :8083 requires a kernel with `7052e26df` (v11), covers decode-vs-prefill interference only (the budget is 0 with no generating slot, so it does not fix prefill-vs-prefill head-of-line blocking: 83.4 s vs 70.9 s budget-off in PB-HOL-1). `target_ms = TPOT_target - margin`, with margin the one-sided held-out P99 residual (211.2 ms/iter at n = 4, INDICATIVE) and the REFIT coefficients (MAPE 3.1% / 3.3% vs 12.84% / 26.32% for the frozen fit). `TPOT_target` is not yet set; it must not be invented.
- **Four scheduler defects of 10-23/24 (all fixed).** An event watcher that re-touched its stamp at each re-arm lost a failure and idled the host 3.7 h; a launcher read the main thread's `Cpus_allowed_list` instead of the union of thread masks (false rc=68 under `OMP_PROC_BIND=spread`); region-lock prints a shared quiet as `SHRD`, which a runner matched only as `SHARED`; two finished rows stayed ARMED. Revoke an unfixed job's grant before its launcher polls.
- **Open, each with a named blocker:** CH-27 awaits its registered row, ufh14 probes await the VRAM-drain fix, and every remaining CPU row needs the whole host quiet.

Sources: [GPU serving tie-in program](../handoffs/completed/mi210-serving-program.md), [KV unified stack rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout), [Prefill budget :8083 stack-change package](../docs/design/prefill-budget-8083-stack-change-package.md), [Workspace-58 progress 2026-10-24](../progress/2026-10/2026-10-24-workspace-58.md)

## Compiled Update — 2026-10-23 (wrap-up sweep 19, workspace-f8): the production :8083 argv does not leak, and how eval harnesses fence the scratch-shape leak

**Confidence: verified** for the GPU-LEAK-1d slopes and the job mitigations (RESULT.json, `job.sh`). The KPF-LB1.1 figure is a **single observation**, not a slope fit.

- **GPU-LEAK-1d: production is not exposed.** 3c4ca599 probed the exact production :8083 argv: 27B Q8 + DFlash2, `-np 4 -b/-ub 512`, `--cache-ram 65536`, `--kv-unified`, q8_0 KV, on the v10 GPU store build. Each arm ran 40 requests, 10 fixed at 4k and 30 varied from 1k to 16k.
  - Own-PID VRAM slope: **1.7 MiB per request with graphs ON and 1.7 with graphs OFF**. By linear extrapolation that is about 9.7k requests to OOM.
  - GPU-LEAK-1b closed with no production mitigation.
  - The 290 MiB per request leak needs the E1 scratch shape (`-np 1 -ub 2048`, `--cache-ram 0`, varied ~8k prompts). Which of those factors matters is not isolated (GPU-LEAK-1e, optional).
  - Graphs-off decode read 0.993x on a host that was not quiet (indicative only, not a speed claim).
- **Fencing the leak in eval harnesses (f8's 7 GPU jobs).** The audit split the jobs by what graphs mean to their verdict:
  - **Correctness jobs** with many requests on one load disable graphs: `kpf13-1-reduced` (about 150-240 requests), `kpf17-4-19-1a-27b-dflash2`, `kpf18-s1-remainder` and KPF-LB1.1.
  - **Timing jobs** keep graphs ON, because graphs are the measured condition, and add an own-pid VRAM guard: `gpu-zos-1a` (28 requests, about 56 GiB worst case), `locals-ufh14-lb7-stall` (a fresh server per session) and `kpf18-item3-v2-sameshape` (gate ceiling lowered from 62.5 to 60 GiB).
- **When a pinned driver strips `GGML_*`, put the variable on the launcher in PATH.** The KPF drivers drop every ambient `GGML_*` from the server env and have no launch-prefix option, but they start the server as `numactl ... taskset ... llama-server` through PATH. A job-local `numactl` shim exports `GGML_CUDA_DISABLE_GRAPHS=1` and `exec`s the real binary. The pid is unchanged, so own-pid, port-inode and KFD checks still hold, and the pinned code is untouched.
  - The guard (`gpu_leak1.sh`) finds the job's own server by listening port plus `/proc` exe. It logs once whether that pid's environ carries the variable, and kills only that pid above 61440 MiB.
  - The first-run log line is the proof that the shim took (KPF-GL1). Without it, "graphs disabled" is an assertion.
- **Observation, relayed to the GPU-LEAK-1 owner.** KPF-LB1.1's capture grew +390 MiB over 13 requests on a private :8083-shaped 27B server. That is more than the 1.7 MiB per request the production argv shows, so the leak's shape dependence is not settled.

### Source References (2026-10-23 wrap-up sweep 19, workspace-f8)

- [gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md) (GPU-LEAK-1b/1d/1e, GPU-ZOS-1a)
- [kv-prefix-fork-and-paged-attention](../handoffs/active/kv-cache-program.md#track-kv-prefix-fork-and-paged-attention) (KPF-13.1, KPF-17.4, KPF-18-S1, KPF-LB1.1 mitigations; KPF-GL1)
- [agentic-serving-harness-fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes) (UFH14-LB7 guard)
- [3c4ca599 progress, 2026-10-23](../progress/2026-10/2026-10-23-3c4ca599.md) (GPU-LEAK-1d result)
- [workspace-f8 progress, 2026-10-23 afternoon](../progress/2026-10/2026-10-23-workspace-f8.md)

---
## Compiled Update — 2026-10-23 (wrap-up sweep 15, 3c4ca599): GPU-LEAK-1 is HIP-graph capture churn (290 vs 0 MiB per request), and no production server is currently exposed

**Confidence: verified** for the probe slopes; **inferred** for the mechanism (a source read, no runs); production exposure is **unmeasured**.

- **Probe result (GPU-LEAK-1a).** v10 GPU store build, Qwen3.8-27B-Q8_0, `-np 1 -ub 2048 -ngl all`, q8_0 KV, `--cache-ram 0`, FA on, 30 requests of ~8k tokens, own-PID KFD VRAM after each request (fit over requests 5..30): **290.26 MiB per request with HIP graphs on (the default) versus 0.0 MiB with `GGML_CUDA_DISABLE_GRAPHS=1`**. This implicates HIP graphs and matches the YaRN gate's ~0.33 GiB per request and its `ggml_cuda_pool_leg::alloc` OOM. Evidence: `/mnt/raid0/llm/tmp/gpu-leak-1-probe-20261023/RESULT.json`.
- **Mechanism hypothesis (no runs).** Graphs are keyed by `cgraph->nodes[0]` in a per-context map with a 10 s idle eviction sweep; a property change resets warmup and the next stable pair triggers a fresh capture plus `hipGraphInstantiate`. Each request goes prefill (varying shapes) then decode, so one capture per request is plausible, with the loss outside `pool_leg` (an OOM retry flushes the pool).
- **Production exposure check (read-only, 13:20Z and 13:25Z).** No MI210 server was running (`orchestrator_stack.py status`: :8083 dead; KFD process table empty; card VRAM flat at 13094912 B at both samples). Past :8083 launches ran graphs on at `-np 4 -ub 512 --cache-ram 65536` with the DFlash2 draft; the log has 0 OOM lines, but no VRAM slope was ever sampled, so past exposure is unmeasured.
- **Open tasks.** GPU-LEAK-1b (mitigation decision: disable graphs, recycle at a VRAM threshold, or nothing if a live slope at the production shape is ~0), 1c (kernel fix on `llama.cpp-experimental` plus an upstream check), 1d (which argv factors are needed to leak).

### Source References (2026-10-23 wrap-up sweep 15)

- [gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md) — GPU-LEAK-1a/1b/1c/1d
- [3c4ca599 progress, 2026-10-23](../progress/2026-10/2026-10-23-3c4ca599.md) — GPU-LEAK-1 root cause and exposure check
- [workspace-f8 progress, 2026-10-23](../progress/2026-10/2026-10-23-workspace-f8.md) — earlier sweep context

---
## Compiled Update — 2026-10-23 (wrap-up sweep 18, workspace-f8): the v10 GPU build leaks VRAM per request on a long-context scratch server

**Confidence: verified** for the observation (own-PID VRAM samples and the failing allocation in the server log); the root cause is not yet isolated.

- **GPU-LEAK-1.** On the YaRN gate's E1 scratch server (`-ub 2048 -np 1`, all layers on GPU, q8_0 KV, `--cache-ram 0`, FA on, ctx 262144 / 524288), the v10 GPU store build's own-PID VRAM rose 36.8 -> 63.8 GiB over 92 requests until OOM, about 0.33 GiB per request. The failing allocation was `ggml_cuda_pool_leg::alloc` from `ggml_cuda_mul_mat_cublas`. Workaround in place: the gate recycles its server at 60 GiB. A GPU probe to isolate it is the next step ([gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md)).
- **Why it matters for serving (inferred, not measured on a serving role).** The leaking image is the v10 GPU store build, so a long-lived production GPU server with a similar request shape may show the same climb. Until the probe reports, a VRAM climb under long-context traffic on the v10 GPU build should be checked against this defect before it is read as KV growth.

### Source References (2026-10-23 wrap-up sweep 18, workspace-f8)

- [gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md) (GPU-LEAK-1)
- [3c4ca599 progress, 2026-10-23](../progress/2026-10/2026-10-23-3c4ca599.md)
- [workspace-f8 progress, 2026-10-23 midday](../progress/2026-10/2026-10-23-workspace-f8.md)


## Compiled Update — 2026-10-22 (wrap-up sweep 14, 3c4ca599): chat-parser failure modes and the interim prefix-cache baseline

- UFH14-LB4 (five crafted strings through four tool-call formats): a call cut mid-arguments returns non-JSON arguments with HTTP 200; a malformed closed call throws (non-stream 500, stream 200 then an SSE error without [DONE]); a cut right after the tool-call open tag is silently dropped as an empty message (the predicted content leak was refuted); double-encoded JSON arguments parse to `{}`. Rule: 500 only when the final parse throws; truncation returns 200. Follow-up UFH14-LB4.2 detects the two silent-loss paths orchestrator-side ([agentic-serving-harness-fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes)).
- UFH14-LB8 interim prefix-cache baseline (202 opencode sessions, 4,093 steps): token-weighted hit 0.915, per-step p50 0.988 but p10 0.124 (a cold tail). Tool gaps p50 3.8 s / p99 66 s versus human gaps p50 48 s / p99 about 1 h, so a retention policy matters only for the human-gap tail ([results](../docs/design/dev-harness-mining-results-20261022.md)).
- Fillers rule 23: subagent briefs that create worktrees must say remove with `git worktree remove`, never `git worktree prune`, sub-repos included ([compute-fillers](../docs/guides/agent-workflows/compute-fillers.md)).

## Compiled Update — 2026-10-22 (wrap-up sweep 10): the 60-820x reload ratio is a transfer bound not a restore cost, and replay and prefix guards land before any live arm

**Confidence: verified** for the recorded HSF-LB1 stall figure (one rep, confounded) and for the harness and test changes (tests, no live replay); **inferred** for what the replay will show, since no live arm has run.

- **CORRECTION to the HSF-4 analytic line below.** "Reload is 60-820x cheaper than re-prefill" is an analytic bandwidth-vs-FLOPs ratio (bytes over the 28.9 GB/s H2D plateau against prefill FLOPs). It prices the copy alone and is not an end-to-end restore cost; cite it only as the transfer-time bound. The measured end-to-end figure from the cache-idle-slots ON arm is a pre-eval stall (TTFT minus prompt_ms) of median 43.5 s at 20-29k cached tokens vs 1.0 s OFF (15 turns, ONE rep, CONFOUNDED: attribution among neighbour idle-saves, own prompt_load and draft resync is open, UFH14-LB7).
- **dispatch.v1 can now key session gaps by tool.** Records carry `preceding_tool` (derived on passthrough from the chat last `tool` message via `tool_call_id`, or from `/v1/responses` `function_call_output` via `call_id`), `turn_trigger` (`tool_result` / `user` / null) and `finish_reason`. Live only after merge and API reload.
- **DS-LB1: static prefix guard and admission-ordering log landed (research branch, unmerged).** Prefix-property tests (reply-prefix, token-prefix, shared-system-trunk) over four synthetic captured-client fixtures use the v10 `test-chat-template` jinja engine and `llama-tokenize` (`vocab_only`, ~100 MB RSS, < 1 s per GGUF); 22 tests, expected outcomes pinned per role. The N-session replay now logs `arrival_seq` and per-session accumulated service time so FCFS-vs-least-accumulated-service disagreement can be computed offline. No live replay has run, so no disagreement number exists.
- **KPF-LB2: the replay harness was amended before its first live arm, and the original sample was mis-shaped.** All 7 "claude" sessions in the original 20-session sample are sub-agent transcripts (0 of 79 live top-level Claude transcripts pass the 200k-char replay cap). Store-wide fan-out of our own traffic: 3,072 sessions, 1,963 sub-agents, child share of requests 73.6%, peak 28 children under one parent, peak 44 concurrent lineages (span upper bounds). Sample reference: within-session ideal 93.4%, cross-session-head 93.5%, provider-realised cache share 93.8%. New arms E (sessions > slots) and F (parent-paused bursts); zero sessions now fail loudly; the opencode V1/V2 layout is detected from `sqlite_master`. The V2 reader is fixture-tested only (the live V2 table is empty), and the E/F knobs need recalibration at the first live arm.
- **KPF-64 keeps the live-history design (operator, 2026-10-22).** The declined `--history reference` alternative would remove 4-slot decode contention (0.80 tok/s per slot) but changes what is measured, since live outputs feed later prompts. The replay adapter now reads the read-only opencode snapshots plus opt-in vault sources (research `ea3c98434`, default off so the seed-64 draw is unchanged; 47 tests).

### Source References (2026-10-22 wrap-up sweep 10)

- [handoffs/active/kv-cache-program.md](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency) — HSF-LB1 correction of the 60-820x line and the dispatch.v1 fields
- [handoffs/active/numa-placement-and-contention.md](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency) — DS-LB1 prefix-property tests and ordering log
- [handoffs/active/kv-cache-program.md](../handoffs/active/kv-cache-program.md#track-kv-prefix-fork-and-paged-attention) — KPF-LB2 amendment, fan-out stats, KPF-64 decision and adapter repointing
- [progress/2026-10/2026-10-22-workspace-f8.md](../progress/2026-10/2026-10-22-workspace-f8.md) — locals-a/locals-c task outcomes

## Compiled Update — 2026-10-22 (wrap-up sweep 7): host RAM is a booked resource, QUEUED means runnable, and the D4 timeout was a wrong estimator

**Confidence: verified** for the recorded D4 root cause and the DS41-1017 server footprint; **inferred** for the RAM-admission and queue rules (adopted and validator-enforced, but not yet exercised across a full calendar); the C2 Q38FN decode comparison is **INVALID** and not citable.

- **RAM is booked like regions.** `ram_admit.sh <need_gib> [ds41]` admits a job only if MemAvailable minus need is at least 64 GiB (earlyoom fires at 40 GiB available); with `ds41` it also refuses while any process maps or names a DS41-1017 shard, so at most one DS41-class CPU server runs host-wide. FILLERS.md column 6 is peak host RAM in GiB = private/anon + file-mapped weights; the DS41-1017 server is 739 GiB (276 private repack + 463 mapped). The root copy of the script awaits an operator D9 ack, since that path is loop plane.
- **Queue semantics (operator: "Being queued implies BEING ready").** QUEUED = ARMED and `ready=y` with a live launcher pid polling its grant id; everything else is BACKLOG with a named blocker and owner. `validate_fillers.py` enforces it, and 11 workspace-58 rows were corrected.
- **Four launcher rules, each from a failure.** One live launcher per grant id (a launcher keeps polling after its window and races the next grant; f8 killed 3 idle pollers). A filler's inner claim must match its FILLERS resources (`akx-all-27b-run` claimed gpu-quiet exclusive plus q0-q3 while booked for the GPU plus 184-191, hit rc=75 and left the MI210 idle about 40 min). Use an explicit interpreter under region-lock (bare `python3` resolved to the orchestrator venv 3.11: f8-day-q0 rc=2). Never `strings | grep -q` under pipefail (SIGPIPE gives a false "wrong build").
- **Failure ownership.** The overnight failures (CT-18 HTTP 400 context overflow, chunk-KV P0 and speech D1 rc=64 from a region-lock call with no claim flags, D4 k5_s4 rc=125) sat unnoticed, and a 05:19Z CPU gap went unused because the FREED watcher died on a zsh no-match glob. Owners now keep a zero-token mtime-keyed watcher and must explain why, fix and re-queue on any failure or run over 1.5x its estimate.
- **D4 k5_s4 timeout root cause: the estimator, not contention.** Modelled 128k prefill 195 tok/s vs about 65 measured; shared-batch decode 7.75 modelled vs about 0.1 (0.08-0.12) tok/s per stream, so the 12,000 s cap was unreachable. GPU contention, stalls, OOM and request timeouts were all refuted. The corrected model re-costs KVU-12.1 8k at about 2.1 h on one quarter / 0.6 h full host.
- **Calendar moves.** Operator directive: DS41-1017 tests other than the noise floor wait for AutoKernel kernel work (the 24-pair floor of 2.862%, valid only for build `dd3d9721c`, stands); the 739 GiB compare server was freed. C2 vs champion on Q38FN CPU decode (37.13 vs 38.29 tok/s, 5 pairs) is INVALID by its own anchor rule (anchor 21-41 vs a normal 47-52 tok/s, CV 19%); the decisive 12-pair re-run is booked in the evening chain.
- **Open operator item.** Whether fillers may export `WINDOW_CONFIRMED=1` inside a granted window: the classifier calls it a safety-bypass flag and it blocks four stage-3 fillers.

### Source References (2026-10-22 sweep 7)
- [docs/guides/agent-workflows/compute-fillers.md](../docs/guides/agent-workflows/compute-fillers.md)
- [progress/2026-10/2026-10-22-workspace-58.md](../progress/2026-10/2026-10-22-workspace-58.md)
- [progress/2026-10/2026-10-22-workspace-f8.md](../progress/2026-10/2026-10-22-workspace-f8.md)
- [handoffs/active/kv-cache-program.md](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout)

## Compiled Update — 2026-10-20 (wrap-up sweep 2): slot-fabric, placement and GPU-lane work picks up DeepInfer-derived measurement tasks

**Confidence: verified** for ratified decisions and the speech-manifest facts recorded in the sources; **inferred** for every new task and trigger below (filed, unrun).

- **Strategy spine (GPU serving tie-in, ratified 2026-07-28).** The deliverable is the slot, not the tenant: the MI210 is a role-agnostic GPU lane, shadow-only (D3) until a bake-off plus the operator's three gates. D1 is batch-shedding elastic duty with lane priority escalations over distillation backfill over shed batch over degraded frontdoor overflow. D6: MTP on the GPU lane is launch-bound (global `params.speculative`), so a mode toggle is a drained relaunch; default MTP off. D2 was amended to a one-tenant set after MiniCPM-o was deprecated and deleted (31/42 versus the Qwen2.5-VL-7B incumbent's 35/42).
- **Two new GPU-lane probes.** GPU-ZOS-1 reads existing `t_decode`/`t_post_decode`/`t_sampl` over a 4-slot DFlash2 window on :8083 (no new build unless logs lack them; prove the symbol in the binary first), reporting the host-gap share; under 3% closes one-step-lag async scheduling, 3% or more opens an experimental-branch design. PB-QCOST-1 fits a quadratic prefill cost model (iteration ms on uncached tokens q and q times cached prefix c) from existing `pb_ms_per_tok` samples and replays the 3x20k + 80k neighbour scenario against the linear budget, reporting decode-under-prefill ratio and solo-prefill delta with the noise floor and its unit.
- **Heterogeneous slot fabric: three new analytic or log-mining tasks, all zero-inference.** HSF-3.1 turns the HSF-3 inter-call gap data into a return-within-T curve per client class (3 min to 7 d) feeding tracked-session TTL, prefix-store retention and the DS41 window-state versus block-state choice (vendor TTLs are a prompt, not a target). HSF-4 computes the reload-versus-re-prefill crossover per lineup model (KV bytes/token and append-prefill FLOPs/token, set against the measured ~28.9 GB/s MI210 H2D plateau and the `--cache-ram` copy rate). HSF-5 costs a write-through host KV mirror for the np4 slots against a 3% decode budget and the HIP-graph-capture interaction; it decides whether a host-tier prototype trigger fires. Design rule retained: mirrored KV traffic must be priced against decode-in-flight on the same link and cores.
- **Fabric invariants still bind every proposal.** One fact per physical resource, realized-first truth, fail-closed residency, and no mid-decode preemption (session handover is the only migration primitive). Aegaeon-style token-level multiplexing and Talaria's cold-pool mechanisms stay declined on axiom 4; HSF-1 launch-phase receipts (measured swap cost C per model and device, leave-one-model-out fit once three sizes have five hot receipts) replace any imported reload seconds. A hysteresis threshold of 0.8 with a drain grace is a starting hypothesis to be replaced by HSF-1 data.
- **Within-role placement.** The state machine (WP-0..3 merged 2026-05-26; forward migration is session-handover because `_migrate_kv` cannot preempt an in-flight decode) gains WP-15: replay-score a KV-length-aware instance selector on recorded dispatch logs (prefer instances whose tokens plus request length stay under 1.05x the fleet mean, weighted by measured shape speed; then fewest requests), report max/mean token imbalance and TTFT-tail deltas on a held-out later window, and keep it only if the gain exceeds window-to-window variation. If replica choice ever gains a load term, Dynamo's default worker cost is the checked reference, but the overlap term needs per-slot prefix state llama-server does not expose.
- **Speech kernel set (speech-v2 manifest).** The next set carries three must-carry gfx90a/ROCm-6.2 patches (whisper FP8 guard, qwentts ggml `b86f6602` argsort, GET_ROWS gate) plus per-launcher ggml isolation. The persistent-threadpool/non-spinning-barrier work (qwentts local-only ggml commit `1310f487`; whisper staged only) is uncommitted and at risk. A rejected hypothesis is recorded: qwen-tts slowdown is core sharing, not thread count (8T quiet about 4x faster than 1T, 94.4 versus 38.3 ms/frame). The whisper WER anchor is 3.37% (whisper.cpp MI210 greedy), not the ratification's 2.35% (faster-whisper CPU arm); a human superseding receipt is needed. Speech champion branches exist on `fork`, with no aggregate handoff yet.

Open questions: whether HSF-3 returns enough eligible pairs to fit any curve (a prior census had zero eligible pairs, 19 records missing session keys); whether GPU-ZOS-1 finds a host gap above 3%. Cross-refs: [KV Cache](kv-cache.md), [Hardware Optimization](hardware-optimization.md).

### Source References (2026-10-20 sweep 2)

- [GPU serving tie-in program](../handoffs/completed/mi210-serving-program.md) — ratified D1-D11, GPU-ZOS-1, PB-QCOST-1.
- [Heterogeneous slot fabric residency](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency) — HSF-1..5, declines.
- [Within-role placement state machine](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine) — WP-15, session-handover constraint.
- [Speech v2 release manifest](../docs/reference/kernel-manifests/speech-v2-manifest.md) — must-carry patches, threadpool risk.

## Latest source review — 2026-10-07

## Incremental synthesis — 2026-10-07: per-call evidence keeps attempts, judges and missing timings distinct

**Confidence: verified** for accepted reader/CLI source contracts and synthetic controls; these controls do not establish organic serving performance or deployment.

The per-call serving reader ingests current and size-rotated JSONL while refusing unstable snapshots, symlinks, malformed/self-hash-invalid records, invalid metrics and duplicate identities. Absent timing yields no tuple, including queue fields; a missing value never becomes a measured zero. Milliseconds and queue wait are lower-better, token rates and draft acceptance higher-better. `cache_n` remains a validated count without an established improvement direction, so it is not projected as an objective.

Optional judge linkage is `serving.caller.parent_request_id == judge.call_id`. The child `request_id` identifies a backend attempt: one judge call may have zero or many attempts. The reader retains this distinction, refuses duplicate matches and disagreeing supplied task IDs, and does not multiply a verdict by attempt count or pool metrics across roles/windows. Unknown launch identity stays unscoped. The shared ClaimTuple grader remains authoritative; a per-call projection cannot invent a native window denominator, placement proof, live coverage, prefill share or judge warrant.

The standalone stack guard now admits only a declared closed-set NUMA mode, supplied explicitly or resolved from the running checkout's topology. Missing or malformed declarations fail closed as `COULD_NOT_CHECK` before validation. This source acceptance does not test real capacity policy or deployment. Its remediation text also now points to the topology-aware stack-change pipeline rather than the NUMA-blind legacy priors compiler.

Two source proposals remain separate from this accepted behavior. The temporary-world swap verifier needs absolute suite targets, explicit project configuration and the invoking interpreter to exercise its six real suites. The shared launch guard also needs the full physical SMT closure of a live CPU-bench claim: excluding logical IDs alone does not isolate sibling threads. Neither proposed source correction proves runtime isolation or grants a service reload.

### Source References

- [Per-call reader contract](../docs/reference/serving-call-reader-contract.md) — metric semantics, custody and judge linkage.
- [Standalone NUMA guard](../docs/reference/standalone-numa-guard.md) — source acceptance and fail-closed declaration.
- [AutoKernel rebuild program](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program) — corrected remediation command.
- [Model-stack update pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) — W4 real-gate proposal.
- [Stack-update finalization](../handoffs/active/stack-lifecycle-program.md#track-standardized-stack-update-pipeline-finalization) — physical SMT closure proposal.

## Source References

- [Per-call reader contract](../docs/reference/serving-call-reader-contract.md)
- [Standalone NUMA guard](../docs/reference/standalone-numa-guard.md)
- [AutoKernel rebuild program](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program)
- [Model-stack update pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline)
- [Stack-update finalization](../handoffs/active/stack-lifecycle-program.md#track-standardized-stack-update-pipeline-finalization)

## Compiled Update — 2026-09-24 (wrap-up #4): the shared-pool serving changes are live

**Confidence: verified** (merge commits, live argv, `status` attestation).

- **Overflow handling merged** as orch `8a0c0944` (plus `5ca21957`, route long context by the frontdoor's live
  per-request limit); 351 targeted tests pass on the merge; API reloaded. `/v1/models` reports the live
  per-request context. Streamed-chat truncation is still undetectable (KVU-3a).
- **Promotion gate green** after the gate-fix merge (orch `ff67bbec`) and the CPU-role reloads on `-ub 2048`
  (18:16–18:18Z) cleared the runtime-attestation drift.
- **`--cache-ram` live** (OP-55 → OP-54): 65536 MiB on :8083, 32768 on :8070/:8074 and the frontdoor halves, 0 on
  :8086.
- **Contention matrix re-benched** by the OP-54 change (topology `4893e37e`, decision grade; worst pair
  architect_critic + worker_vision 0.08), which resolved SSU-F14 and unblocked `stack_manifest.py` commits.
- The GPU and CPU placement facts voice work depends on are in [`cpu-speech-contention-20260924.md`](../docs/reference/speech/cpu-speech-contention-20260924.md).
- **CPU speech placement decided 2026-09-24 (KVU-11b): the operator chose D, no change,** pending their own STT/TTS
  integration plan. The collision stays a known, accepted hazard: a speech request (STT :9000 on 0-23, TTS :9002
  on 24-39) that arrives while :8070 or :8074 generates at `-t 96` on 0-95 wrecks both sides. Do not re-propose
  partitioning or a decode throttle as standalone work.

### Source References (2026-09-24, wrap-up #4)

- [`kv-unified-stack-rollout.md`](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) — KVU-2, KVU-3, KVU-4a, KVU-11b (decision D).
- [`CURRENT-CAMPAIGN.md`](../handoffs/active/CURRENT-CAMPAIGN.md) — the accepted-hazard line.
- [`model-stack-single-source-update-pipeline.md`](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) — SSU-F14.
- [`2026-09-24-main-ak-seat.md`](../progress/2026-09/2026-09-24-main-ak-seat.md) — *GPU residency applied*.

## Compiled Update — 2026-09-24: shared-KV-pool serving — orchestrator overflow handling and the serving-engine steal list

**Confidence: verified** for the llama-server behaviour (frozen v10 tree `ffc1bac82`, `file:line` reads in the package and audit — **source-read, not exercised under load** except the MTP pool-full repro) and for the branch/gate state (commit SHAs and test count as recorded in the handoff and progress log). The branch is **pushed, not merged**, so nothing below is live serving behaviour yet. Why the pool is about to be shared at all — production was never unified, `-np` disables the server's auto-unified KV — is on [kv-cache.md](kv-cache.md) (2026-09-24 section).

### What llama-server v10 does, and lacks, under one shared KV pool

- **Admission is per-slot `n_ctx` only.** The server checks the prompt against `slot.n_ctx` (`server-context.cpp:3303-3310`, HTTP 400 `exceed_context_size_error`); it never checks pool occupancy or `max_tokens`. With `ctx_shift` off (the default) generation that runs out of room stops silently at `n_ctx − 1` with `truncated = true` (`finish_reason: length`).
- **Exhaustion is abort-all.** When `llama_decode` finds no free cells: purge idle slots (first idle slot holding tokens — not LRU, per the source's own TODO), halve `n_batch` down to 1, then throw "Context size has been exceeded." and fail **every** in-flight request (package §4.4). The upstream fix — "terminate only the largest active slot/sequence" — is a `// TODO` at `server-context.cpp:3760`. On the MTP 27B the measured pool-full shape is different again: one request fails with a speculative sub-batch exception (4/4 runs; kv-cache.md).
- **The prefix tiers exist but the policy is thin.** Per-slot LCP pick (`--slot-prompt-similarity`), a RAM prompt cache (`--cache-ram`, default 8192 MiB) with **FIFO** eviction (`server-task.cpp:1834-1850`), disk slot files (`--slot-save-path`). **No LRU anywhere**, no paging (one contiguous cell array per stream), and `--cache-reuse` is disabled on the recurrent/hybrid contexts (**inferred** by the audit) — so recurrent-state context checkpoints (`--ctx-checkpoints`, default 32) are the hybrids' only partial-prefix reuse.

Against this, the production engines (vLLM, SGLang, TGI, TensorRT-LLM) share four properties, in the audit's order: admission is a **token budget** (prompt + reserved decode) against the real free pool; on exhaustion they **evict one victim and requeue it**, never all; prefix reuse is a **first-class tier** with LRU/priority eviction; rejection is **explicit and arithmetic** (vLLM refuses `prompt + max_tokens > max_model_len` with the numbers in the message).

### The orchestrator branch: `feat/context-overflow-handling-20260924` @ `8bbe2a3c`

Because the kernel is frozen, all of this is built orchestrator-side. Pushed, **not merged**, 80 tests.

- **`fca70439`** — detects both overflow kinds on all four transports; resolves each server's limit from `/props`; admits by **FCFS token reservation** per URL (a lone request is always admitted; the wait is bounded by the request deadline, else 1800 s); recovers by bounded retry → one reroute (default target `ingest_long_context`) → typed **413** (too large for the role) or **503 + `Retry-After`** (pool stayed exhausted). Its `fits()` test (`prompt + max_new < n_ctx`) is stricter than the server's and never truncates a prompt.
- **`8bbe2a3c`** — admits against **live `/slots` occupancy**, not only its own tickets (covers clients that bypass it, e.g. opencode → :8083); **adaptive decode reservation** (SGLang's `new_token_ratio` pattern); a **bounded queue** that returns 503; the **`max_tokens` clamp** against `n_ctx − prompt`; **`context_length` on `/v1/models`**; classifies the MTP sub-batch exception as `pool_exhausted` and split truncation as `context_limit`.
- Already closed by the branch (package §10): the 20,000-**character** long-context routing threshold (now tokens and capacity-fenced), the silent 32768 compaction fallback, and the unhandled 400 / "Context size has been exceeded." paths.
- **Open:** streamed-chat truncation is undetectable — the stream carries no token counts (KVU-3a: request `stream_options.include_usage` or count streamed tokens). The merge waits on **OP-55**: reroute roles (add `architect_critic` at 262144?), the long-context threshold (~5k tokens now), `cache_ram` sizes, an unbounded-generation cap, an opencode bypass. Then the owner runs the API-only reload.

### The steal list, and where each item landed

Ranked (audit §5): **1** T2 admit against real `/slots` occupancy · **2** T3 adaptive decode reservation · **3** T6 + T7 `max_tokens` clamp and `context_length` advertisement · **4** T8 size `cache_ram` per server · **5** T5 bounded queue → fast 503 · **6** T4(a) orchestrator-side preemption · **7** T9 cache-aware ordering · **8** T14 verify context checkpoints are live.

| Item | Landed as |
|---|---|
| T2, T3, T5, T6, T7 | on the overflow branch (`8bbe2a3c`) |
| #4 T8 `cache_ram` sizing | **KVU-2** (OP-55): 65536 MiB on :8083 (floor 24576), 32768 on :8070, 16384–32768 on :8074, 0 on :8086; compiles to `-cram` already |
| #6 T4(a) cancel the youngest/lowest-priority in-flight request, optionally `POST /slots/{id}?action=save`, requeue idempotently with the same id | **KVU-5** — the only way to turn abort-all into one recompute without touching the kernel; must preserve the FCFS no-starvation invariant |
| #7 T9 stop pinning `id_slot` on unified servers; bounded longest-prefix-match bypass (≤1 skip per waiter) | **KVU-6**, coordinated with INF-05 KV-3 (native LCP slot pick — the same lever) |
| #8 T14 `created context checkpoint` read at `-lv 4` | **KVU-1c**, folded into the :8083 serving proof |

**Explicitly not stolen:** T11 paged KV (infeasible on llama-server's single cell array); **T4(b) kernel-side single-slot eviction** — the upstream TODO, a **v11 experimental-kernel candidate, guarded** by the standing no-kernel-research-until-champion-consolidation rule (filed with the MTP pool-full exception as KVU-7); T10 per-step long-prefill caps (no lever on the frozen kernel); T13 in-engine priority retention.

### Promotion-gate state

`fix/promotion-gate-red-20260924` @ **`d7ab368e`** (pushed, not merged). Stale tests were re-fixtured to the 2026-09-22 lineup, sources pinned repo-relative and derived artifacts recompiled — 14 errors → 4 (`aa322456`). The operator chose **option A**: `9692c7f9` was merged as `d7ab368e`, so strict counts `general_suite_quality` as **per-axis evidence, never as `overall`**, and **strict is green**. The only remaining failure is **runtime attestation**: :8070, :8074, :8080 and :8180 run `-ub 8192` live while K4 declares 2048 — inert, because the effective ubatch was already 2048 by clamp (2026-09-23 K4 section below); :8083 rides KVU-1. **KVU-4a**: the owning session reloads those four after the running speech test, merges, and re-runs `stack_change_pipeline.py check --numa-mode both --run-promotion-gate` to green — never while the shared orchestrator clone holds another session's uncommitted edits. The role-purpose critic-suite gap stays open as **SSU-F16** (build the architect_critic critic-suite instrument, RTG-19).

### Source References (2026-09-24, shared-pool serving)

- [kv-unified-stack-rollout.md](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) — RTG-57: KVU-0e branch contents, KVU-2/3/3a/4/4a/5/6/7, OP-54/55/56.
- [serving-engine-technique-audit-20260924.md](../artifacts/operator/serving-engine-technique-audit-20260924.md) — engine comparison, llama-server v10 gaps with `file:line`, technique matrix T1–T14, ranked steal list and the not-stolen set.
- [stack-change-kvu-20260924/PACKAGE.md](../artifacts/operator/stack-change-kvu-20260924/PACKAGE.md) — §4.4 shared-pool failure mode and idle-slot clear; §10 follow-ups the branch closes.
- [kvu-stack-inventory-20260924.md](../artifacts/operator/kvu-stack-inventory-20260924.md) — §3: no orchestrator consumer read `/props` or handled the context-size 400 before the branch.
- [progress/2026-09/2026-09-24-main-ak-seat.md](../progress/2026-09/2026-09-24-main-ak-seat.md) — *What was built*: branch and gate SHAs, 80 tests, option A, the four `-ub` attestation mismatches.
- [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) — SSU-F16 critic-suite instrument.
- [dynamic-stack-concurrency.md](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency) — K4 (the `-ub` clamp behind the attestation mismatch).

## Compiled Update — 2026-09-23 (later): `-ub` without `-b` is silently inert — llama.cpp clamps `n_ubatch` to `n_batch`

**Confidence: verified** — the clamp (`cparams.n_ubatch = std::min(cparams.n_batch, n_ubatch)`) is quoted from llama.cpp in `dynamic-stack-concurrency.md` K4, and the missing `-b` was confirmed in `orchestrator_stack.py`'s command builders; the regenerated priors show all 11 default-mode roles at 2048.

### Key findings

- **K4: a declared micro-batch size the binary will never honor.** The frontdoor's launch recipe passed `-ub 8192` with no `-b` flag. llama.cpp clamps the effective micro-batch to `min(n_batch, n_ubatch)`, and `n_batch` defaults to **2048** when unset — so the effective micro-batch on every launch was 2048, not the declared 8192. Any reasoning that assumed an 8192-wide micro-batch on this launch was wrong; the flag was cosmetic. ([dynamic-stack-concurrency](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency) K4)
- **The fix declares the truth instead of an aspiration.** Rather than adding `-b 8192` (which changes prefill memory and batch-scheduling behaviour, not just a number), the launch config now **declares `n_ubatch` as 2048** — its own already-effective value — so the descriptor matches what the process actually holds. K4a is filed separately to evaluate genuinely raising the ceiling via `-b 8192`, since that is a different, costed change rather than a one-line correction.
- **Same defect shape as elsewhere on this KB: a downstream clamp or default silently wins over a declared knob.** The generalizable rule is the same one this page and `hardware-optimization.md` apply repeatedly to kernel knobs: never trust the flag you passed — check the effective value the running process actually holds. Here the check is one `min()` call in the server's own argument parsing, and it would have taken one read of the source to catch before, rather than after, reasoning was built on the wrong number.

### Open questions

- Should the frontdoor pass `-b 8192` to get a genuinely wider micro-batch, and what does that cost in prefill memory and scheduling? Not yet evaluated (a measurement question, not config hygiene).
- K4a — the research master registry still declares `server_defaults.ubatch_size: 8192`; nothing reads it today, but it restates the inert value.

### Source References (2026-09-23, K4)

- [dynamic-stack-concurrency.md](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency) — K4 (the clamp and the inert flag), K4a (the filed follow-up).
- [routing-and-optimization-index.md](../handoffs/active/routing-and-optimization-index.md) — RTG-11 pointer row.
- [non-inference-backlog.md](../handoffs/active/engineering-hygiene-backlog.md) — NIB2-73b: the `stack_change_pipeline update` that declared the corrected 2048 value and regenerated the derived registry chain.

## Compiled Update — 2026-09-23 (wrap-up compile): a lineup change is a multi-surface change, and the MI210 headroom is now measured rather than predicted

**Confidence: verified**. The VRAM figures come from six verified load cycles (360 samples at 0.25 s), and the test counts come from pytest runs. The file list is the cutover's own discovery record.

### Key findings

- **The operator-signed lineup patch touched one file. Going live needed eight more.** The patch edited the master `model_registry.yaml`. Each further file was found only by running the next step and reading its error. The ones that would have done the most damage:
  - **`orchestrator_stack.py:1248`**: `LAUNCH_CONTEXT_TOKENS["ingest_long_context"]` raised a KeyError at import once that role became an alias, which crashed every entry point.
  - **`stack_templates/default.yaml`**: still listed gemma4, the 122B and Next-80B, so it would have relaunched all three retired models.
  - **`server_mode.frontdoor.model_role`**: named the non-MTP artifact, a role-server conflict once the worker lane joined.
  - **`stack_topology.yaml`, `launch_manifest.yaml`, the procedure enum and stale `roles.*` rows**: parity and strict-guard failures.

  The same day's audit corrected the session's own claim: the compile order **is** documented (`stack_topology.yaml:5-8`, `stack_change_pipeline.py:1195`, two runbooks). What is genuinely missing is narrower: a lineup-change surface checklist naming which hand-edited files a role move touches. Recompiling in the wrong order produces errors that read as content problems but are staleness. ([kernel-promotion log](../progress/2026-09/2026-09-22-kernel-promotion.md) Addendum 2)
- **The structural cause is restated derivation, and the fix is a rule plus a derivation.** `port_map`, `role_launch_meta`, `numa_config`, the procedure enums and `roles.*` each independently restate `server_mode.*.shared_with`, and nothing recomputes them. The rule, now in the stack-change skills' `DERIVATION.md`: *a restatement may exist only if its gate recomputes from source and diffs*. The skills that apply it are `stack-change` (the umbrella and only entry point), `retire-model`, `change-role`, `change-topology`, and a repaired `kernel-promotion`. Every script each SKILL.md names was run against the live trees, including negative cases. The durable fix is SSU-F4, deriving the surfaces instead of restating them. ([kernel-promotion log](../progress/2026-09/2026-09-22-kernel-promotion.md) Addendum 3, [model-stack-single-source-update-pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) SSU-F4)
- **The same defect one layer down, in the tests.** Eleven `test_stack_priors_compiler.py` failures (`assert [8070] == [8072]`) were fixtures restating the pre-lineup ports (SSU-F5). They were fixed by **recomputing** the expectations from `port_map` / `numa_config` / `shared_with` rather than repinning, and the suite went from 11 failed to 35 passed. A pytest plugin that moves the worker lane a second time shows 34 of 35 tests following the move with no edit. It is kept as a standing regression against the next lineup change. A green suite here is load-bearing: `compile_stack_priors` refusing is what blocked the cutover for 40 minutes. ([model-stack-single-source-update-pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) SSU-F5)
- **A degraded-mode fallback still routes three roles to a fleet that no longer exists (SSU-F8).** `src/config/models.py::_LEGACY_SERVER_URL_FALLBACKS` gives `worker_general`, `worker_math` and `toolrunner` the `:8072/:8082/:8182` ports. Those ports have not existed since 2026-09-22; all three roles are aliases on frontdoor `:8070`. The dict is consulted in exactly the mode it exists for: priors unreadable, no runtime facts, fresh checkout. There these roles would resolve to nothing listening. It reads correct today only because live runtime facts win. The fix is not three edited rows but a **sixth surface** in `check_shared_with_derivations.py` (an alias's fallback must equal its host's). Eleven neighbouring failing tests come with it. Two need more than a literal fix:
  - a reader disagreeing about half-instance ports (`assert [8080] == [8080, 8180]`);
  - a stale parity exception still live in `launch_manifest.yaml` that pre-excuses the next real divergence.

  ([model-stack-single-source-update-pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) SSU-F8)
- **A host-only alias is not a role, and two consumers forgot it (SSU-F12).** The cutover kept `server_mode.worker`
  (alias_of frontdoor) in `shared_with` so legacy lookups resolve; it therefore compiles `deployment_status: live_stack`.
  The q_scorer stack-priors path then scored `worker` as its own role, and the stack-template parity check made
  `cmd_start(validate_only=True)` **hard-fail** ("live stack-prior role 'worker' is missing from default stack
  template") — a stack start would have refused. Both now skip any live-stack name that is not a canonical `Role`
  (orch `42e304ac`, `8d7633d0`). Rule: derive "is this a role?" from `Role.from_string`, never from presence in the
  priors. Ten more tests still encode the pre-cutover topology (SSU-F13).
- **The contention matrix is a pre-commit gate, and it is stale (SSU-F14).** `check_contention_matrix_fresh.py`
  refuses any commit touching `stack_manifest.py` while `contention_matrix.yaml`'s topology hash disagrees with live
  `NUMA_CONFIG` (171f86f9 vs 1c548fce, last refreshed 2026-08-23). Refreshing it is a live bench sweep, so every
  capacity-gate change — including the prepared speech-VRAM fold (INF-41 S-11a) — waits on an inference session.
  ([model-stack-single-source-update-pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) SSU-F12..F14)
- **MI210 VRAM headroom, measured.** Six verified cycles exercised all three transient allocators: the 27B at a 15,177-token prompt, a real image through VL-30B's mmproj, and whisper transcribing. The two questions were answered separately:

  | question | answer |
  |---|---|
  | does the card fragment? | **No.** Troughs 63.069 → 63.084 GiB: a 16 MiB one-time settle over three cycles, then flat. |
  | transient headroom needed? | **0.016 GiB** for all three allocators combined. |

  The earlier claim that "the card also fragments" had been invented without measurement, and this run falsifies it. The static sum was wrong the other way. Usable 63.98 GiB minus 63.069 GiB steady under load leaves **0.91 GiB free, against a predicted 3.15**. The 27B holds 38.61 GiB, not the ~33.7 its declaration implies. Raising the 27B from 196608 to 262144 context costs +2.13 GiB of KV, so it is **not affordable**, and n_ctx 196608 now stands for a measured reason. The per-buffer decomposition that later explained the gap is in the section below. ([kernel-promotion log](../progress/2026-09/2026-09-22-kernel-promotion.md) Addendum 3, report `epyc-inference-research/data/gpu-mi210/vram-headroom-20260922/report.json`)
- **The KV over-declaration changed a lineup decision.** `kv_kib_per_token_f16` was 4.06x too high for six fleet models, because Qwen3.6/3.8 keep a KV cache on only every 4th layer. Measured per-token KV is f16 64.0 / q8_0 34.0 / q4_0 18.0 KiB, against a declared 260.0. With it corrected, Qwen3-VL-30B did not need to leave the GPU. The operator's allocation is the 27B at n_ctx 196608 q8_0 plus VL at 65536 q8_0. The error ran in the direction that refuses feasible lineups, and it nearly bought a KV-quantization quality trade-off for a VRAM problem that did not exist. ([kernel-promotion log](../progress/2026-09/2026-09-22-kernel-promotion.md) Addendum 2)
- **Retired weights: deprecate the rows first, then delete.** About 544 GiB across gemma4, Next-80B and Qwen3.5-122B cleared the process and role checks: no `/proc/*/maps` mapping, and no live role reference. But seven live, non-deprecated `*_local` catalogue rows still name those artifacts, and three already point at absent files. The lineup patch deprecated the role-holding rows but not the exact-artifact rows beneath them. `retire-model` refuses exactly this case. The deprecation can be done now; the deletion is the operator's. ([model-stack-single-source-update-pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) SSU-F1)
- **`runtime_attestation` is clean.** `_runtime_attestation_warnings()` returns 0 once the alias KeyError fix is in place, so the live fleet matches the compiled priors. ([kernel-promotion log](../progress/2026-09/2026-09-22-kernel-promotion.md) Addendum 3)
- **Reporting discipline that the cutover cost the hard way:** report what a command *returned*, not what it was expected to do. "The stack is coming up on the new lineup" was written after it had already died at the registry validator. "PROMOTED AND SERVING" was written before the freeze was cut. ([kernel-promotion log](../progress/2026-09/2026-09-22-kernel-promotion.md))

### Open questions

- Is SSU-F4 (derive the five restating surfaces) scheduled, or does the hand-enforced skill discipline stay the only guard?
- What does `--spec-draft-n-max` 8 → 4 cost in tokens/s on the 27B? It frees ~1.3 GiB and is the missing input for any 262144 decision.

### Source References (2026-09-23 wrap-up compile)

- [2026-09-22-kernel-promotion.md](../progress/2026-09/2026-09-22-kernel-promotion.md) — Addendum 2 (lineup cutover surfaces, kv_kib correction, conduct record) and Addendum 3 (runtime_attestation, VRAM headroom, retired weights, the skills and DERIVATION.md).
- [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) — SSU-F1, SSU-F4, SSU-F5 outcome, SSU-F8, SSU-F10.
- `epyc-inference-research/data/gpu-mi210/vram-headroom-20260922/report.json` — the six-cycle headroom report (carries its exercised workload).

## Compiled Update — 2026-09-23: the served process does not run its own recipe, and the VRAM decomposition is now READ rather than subtracted

**The registry's `recipe:` block is decorative.** `architect_critic` declares
`threads: 48`, `cpu_shape: NUMA_FULL_T48` and `env: {GGML_NOHUGEPAGE_PROCESS: '1', GGML_FA_SPLIT_KV: '0'}`.
The live process runs `-t 96` and carries none of the declared knobs. Cause: **nothing reads `recipe.env`**
— a grep for any consumer across `scripts/` and `src/` returns zero hits. `build_launch_env()`
(`scripts/server/stack_env.py:258`) composes from a canonical OMP block plus `_role_env_overrides()`,
which reads `_ROLE_ENV_BLOCKS`, a hardcoded dict in that same file; for `architect_critic` it holds
exactly `{'GGML_NUMA_REPACK_INTERLEAVE': '0'}`. `cpu_shape: NUMA_FULL_T48` has no definition in
`stack_numa.py`, so the thread count falls through to 96.

Two things make this worse than hygiene. `GGML_IQK=1` *is* live — because it is a launcher default, not
because the recipe asked — which is exactly why the arrangement looked like it worked. And
`GGML_NOHUGEPAGE_PROCESS=1` is **CHAMP-2, ADOPTED 2026-09-08 by operator ruling**, a SESSION-unit knob
that must be exported at launch: an adopted optimisation is not reaching production and nothing detects
it. *(Direction only — the recipe module sets `THP_SHIM["magnitude_claimed"] = False` deliberately; the
86.4% figure in its tests is about conflating the two THP knobs, not this shim's own effect.)*

**Consequence for every claim measured on a live port**: a serving number describes the DEPLOYED
configuration, which may not be the recipe's. The architect quality gate runs against `:8074` at `-t 96`
without the shim, while the recipe's recorded 43.281 t/s (`bin-r1 10303 vs ef81196d5` two-commit instrumentation delta, hot harness, retired `IQ4_XS-uniform`; measurement pin is `build 10241`) was taken at `-t 48` — the two
must never be quoted against each other.

**Separately, the MI210 27B VRAM decomposition is now read from the kernel** (`LLAMA_ARG_LOG_VERBOSITY=4`
at a bench boundary; the reload was refused twice before that by the bench guard, correctly):

| ROCm0 component | MiB |
|---|---:|
| model buffer | 26402.70 |
| target KV (q8_0) | 6528.00 |
| recurrent (RS) buffer | 2693.25 |
| target compute buffer | 1472.33 |
| draft KV (f16, 1 layer) | 768.00 |
| draft compute buffer | 656.06 |
| **total** | **38520.34 (37.62 GiB)** |

Two confirmations fall out. The KV line reads `98304 cells, **16 layers**` on a 64-block model — that is
`full_attention_interval = 4` stated by the server itself, where the capacity model's corrected
`kv_layers()` had only inferred it from a GGUF key; the 4.06x KV over-declaration is now confirmed at both
ends. And `2 cells, 64 layers, 2 seqs **8 rs_seq**` prices the MTP recurrent cache at ~0.329 GiB per unit
of draft depth, so `--spec-draft-n-max` 8 → 4 returns ~1.3 GiB. **What that costs in tokens/s remains
unmeasured** and is the input the 262144-context decision actually needs.

**Standing gap**: the whole breakdown is suppressed by a launcher default, so every GPU role here is
un-auditable for VRAM between reloads. A capacity model that cannot be checked against the kernel's own
numbers is one nobody can falsify.

**Sources**: `artifacts/operator/vram-gap-27b-20260923.md`,
`handoffs/active/stack-lifecycle-program.md` (SSU-F3, SSU-F7/F11, SSU-F10),
`progress/2026-09/2026-09-23-main-kernel.md`.

## Compiled Update — 2026-09-22: v10 is the first kernel served from the store, and GLM-5.3-Flash is retired for DeepSeek-V4.1-Flash

**Confidence: verified** for the store cutover, freeze and serving checks (live `/proc/<pid>/maps`,
real completions); **unmeasured** for DeepSeek-V4.1-Flash inference, because no runtime on this host
loads it yet.

### production-consolidated-v10 = `ffc1bac82`, build 10303, frozen

- **Store side.** `kernels/production/{cpu,gpu}` now point at versioned, relocatable
  (`RUNPATH=$ORIGIN`) builds `kernels/builds/{cpu,gpu}-20260921-ffc1bac82`. The v9 rollback anchors
  `archive/{cpu,gpu}-20260810-0db32c06e` were populated for the first time since the store was created
  on 2026-07-31. A first attempt shipped 2 binaries instead of ~90 (`--target llama-server llama-bench`)
  and was rolled back through that anchor, the first real use of the rollback path. `verify_kernel_store.sh`
  now asserts the five companion tools that the executor resolves
  ([kernel promotion log](../progress/2026-09/2026-09-22-kernel-promotion.md),
  [2026-09-21 PART 3](../progress/2026-09/2026-09-21.md)).
- **Freeze side.** The operator cut `production-consolidated-v10` at `ffc1bac82`. `0db32c06e` is an
  ancestor, so this is a clean version-past. No commit was made in the frozen tree: the overlay
  `CLAUDE.md` drift is two lines of an HTML comment, and committing it would have broken the
  `HEAD == binary-embedded commit` correspondence. `verify_llama_cpp.sh` now takes source identity
  from the frozen tree and binary identity from the store, because the tree's own `build/` dirs still
  hold v9. The ratification (`ratify_v10_final_freeze_20260922.json`) is prepared for the operator to
  sign, not self-signed. AutoKernel's `resolve_frozen()` picked up v10 with no intervention.
- **Serving proof.** 18/18 servers map ggml only from the v10 store (0 cross-tree), both GPU roles map
  `libggml-hip`, 12/12 ports answer `/health`, and five roles returned correct completions.
- **A promotion is not "just a symlink move".** The stack-change gate refused the launch with 36 errors
  because `derived/stack_priors.yaml` pins concrete per-role binary paths. The fix is
  `stack_change_pipeline.py update`, not the bare `stack_priors` CLI. The bare CLI has no `--numa-mode`
  and compiled the legacy single-port lineup, so it was reverted. The guard's own remediation string
  still points at the numa-blind command (R23-70). Other residue was filed as R23-71 (a live
  `--skip-stack-change-gate` in benchmark automation) and R23-72 (`executor.py` fallbacks still
  hardcode v9 paths) in [the rebuild program](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program).

### GLM-5.3-Flash retired, DeepSeek-V4.1-Flash is the novel-under-test model (INF-69 → INF-77)

- The operator deleted the GLM-5.3-Flash UD-Q4_K_XL artifact (186 GB), both DFlash2 drafters and the
  three `llama.cpp-experimental-glm53-*` worktrees. The branches remain pushed (`f8e2668b6`,
  `c463f601b`, `7c78663de`). INF-69 moved to
  [completed](../handoffs/completed/glm53-flash-evaluation.md) with T2/T4/T15 closed unrun, so **there
  is no GLM-5.3 quality verdict** ([2026-09-22](../progress/2026-09/2026-09-22-main-dsv41.md)).
- The successor is [`deepseek-v41-flash-evaluation.md`](../handoffs/active/deepseek-v41-flash-evaluation.md):
  `deepseek-ai/DeepSeek-V4.1-Flash`, 763B MoE, 384 experts top-6 + 1 shared, 40 layers, 3 native MTP
  layers, Engram tables at layers 1 and 14, hyper-connections, cross-layer KV/indexer sharing, and a
  two-level sparse-attention selection. The serving artifact is `antirez/deepseek-v4.1-flash-gguf` Q4
  (~483 GiB). It has Q4_K routed experts, Q8 attention/shared/output, and ~189 GiB of native-FP8 Engram
  rows that can be streamed from disk. The download started 2026-09-22 at ~11 MB/s. This artifact was
  chosen over vcruz305's Q4_K_M because that one strips the MTP layers.
- **The GGUF architecture is `deepseek41`, which no llama.cpp runtime on this host registers.**
  Production knows only `deepseek4`. Upstream conversion (#28696) is open, and runtime WIP on
  vcruz305's `runtime/deepseek41` still lacks sparse attention. An experimental port is required
  (DS41-B0 recommends a hybrid: build on `deepseek4` and use vcruz's Engram/loader as reference only).
  It must include an Engram FP8-row get_rows/dequant op and native 3-layer MTP, because the operator
  requires speculative decoding.
- The reviewer gates (REV-02, [GC-1a/2a/3a](../handoffs/active/reviewer-control-plane.md#track-glm52-reviewer-capability-gates))
  were retargeted a second time and are now blocked on the V4.1 port, load/coherence and
  sparse-attention gates. The model-agnostic corpus, K-of-M protocol and schema lane carry over. The
  GLM `indexer_top_k` schedule and quant profile are VOID for the new subject. GC-4b sizes the always-
  resident set at ~294 GiB plus KV, and residency stays an operator decision.

## Compiled Update — 2026-09-25: public distribution is downstream of the serving store

**Confidence: verified** for the published tag, release assets, binary identity, and fresh-extract
checks. The public release is a convenience distribution surface, not a serving authority.

- The llama.cpp release is anchored to immutable tag `production-consolidated-v10` and source commit
  `ffc1bac82eeca6f9099e1ccd9ba49703c460a115`, while live CPU/GPU serving remains selected by
  `/mnt/raid0/llm/kernels/production/{cpu,gpu}`. A GitHub tag or release must never select the binary
  used by production.
- The release covers only the llama.cpp CPU and gfx90a/ROCm surfaces. The frozen
  `production-speech-v1` whisper.cpp and qwentts.cpp kernels require separate release identities or
  an explicitly versioned kernel-set manifest; they must not be implied by a llama.cpp release.
- Future promotion packages must be assembled from versioned store targets and include provenance,
  checksums, runtime layout, a weights-not-included warning, recipes, and a verifier that executes
  the freshly extracted binaries. The first v10 package was verified after extraction but did not
  include native store `PROVENANCE.md` or store `SHA256SUMS`; that gap is recorded rather than
  silently treating the package as the future template.

### Source References (2026-09-25)

- [kernel-freeze-runbook.md](../docs/reference/kernel-freeze-runbook.md) — section 8g, the downstream
  public-distribution checklist.
- [production-release-v10-20260925.json](../artifacts/operator/production-release-v10-20260925.json)
  — release URL, asset hashes, binary verification, scope, and documented provenance gap.
- [2026-09-25-codex.md](../progress/2026-09/2026-09-25-codex.md) — session verification and published
  commit record.
- [ratify_v10_final_freeze_20260922.json](../artifacts/operator/ratify_v10_final_freeze_20260922.json)
  — frozen production identity and ratification boundary.

### Source References (2026-09-22)

- [`progress/2026-09/2026-09-22-kernel-promotion.md`](../progress/2026-09/2026-09-22-kernel-promotion.md) — store cutover, freeze addendum, verifier re-point, overlay non-commit
- [`progress/2026-09/2026-09-21.md`](../progress/2026-09/2026-09-21.md) — PART 2/3: champion defects, partial-build rollback, derived-layer regen, serving verification
- [`progress/2026-09/2026-09-22-main-dsv41.md`](../progress/2026-09/2026-09-22-main-dsv41.md) — GLM-5.3 deletion, V4.1 download and fetch, keeps preserved
- [`deepseek-v41-flash-evaluation.md`](../handoffs/active/deepseek-v41-flash-evaluation.md) — INF-77 artifact identity, runtime status, gate translation
- [`glm53-flash-evaluation.md`](../handoffs/completed/glm53-flash-evaluation.md) — INF-69 closure banner
- [`glm52-reviewer-capability-gates.md`](../handoffs/active/reviewer-control-plane.md#track-glm52-reviewer-capability-gates) — disposition gate 2, GC-4b sizing
- [`autokernel-rebuild-program.md`](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program) — R23-70/71/72

## Compiled Update — 2026-09-17: the MTP n-max 8 grid is not the batched optimum, the contention waiver now separates lineup servers from foreign ones, and topology tests are green again

**Confidence: verified** for the INF-61 grid values, the contention-gate code and tests, and the stack-priors git evidence. The n-max 4 vs n-max 8 comparison is only an **observation**: it is cross-session and has no ABA.

Three changes landed on the serving plane on 2026-09-16. First, re-collecting the Qwen3.8 np×depth grid at the measured single-stream optimum (MTP `n-max 8`) produced a grid that is *worse* than the withdrawn n-max 4 grid once more than one slot is in flight. The single-stream optimum therefore cannot be assumed to be the serving optimum. Second, the contention attestation no longer waives *every* llama process; it waives only processes on declared lineup ports. Third, the derived `stack_priors.yaml` again carries every fleet's full instance, and the named topology tests pass.

### Key findings

- **The INF-61 grid on v9 (`0db32c06e`/`10125`, HIP binary sha `21cfb750`), MTP n-max 8, unit = launch, category CANDIDATE.** 18 launchable cells × 2 passes, 36/36 ok, with residency proven and host threads fenced to 184-191. The 6 cells np16 @16k/32k and np32 at every depth failed at startup (`failed to allocate ROCm0 buffer`), so they are capacity skips. Mean aggregate decode t/s at 2k: np1 46.4, np2 63.0, np4 91.8, np8 112.3, np16 116.8. Between-launch spread reached 13.6%, and MTP acceptance was 0.39–0.47. Research evidence commit `0a711890`. ([gpu-candidates](../handoffs/active/model-evaluation-queue.md#track-gpu-candidates-surface-qwen38-update))
- **n-max 8 does not beat n-max 4 at np≥2.** Examples: np8/2k 112.3 vs 157.3, np16/2k 116.8 vs 153.5, np2/8k 59.8 vs 66.6. Single-stream is level (46.4 vs 47.6 at 2k). The 2026-08-15 n-max 4 grid also launched np32 @2k (141.1 t/s), which OOMs at startup under n-max 8. **The comparison is cross-session**: the 2026-08-15 grid used one launch per cell and different containment, and each launch serves only `np` questions with heavy truncation at 2k. **Consequence:** no cell ships as "best config" without a same-window n-max 4 vs 8 ABA at np≥2. This qualifies the earlier record that the n-max 4 grid sat "~8.7% under the measured optimum": the 8.7% came from a single-stream depth sweep. ([gpu-candidates](../handoffs/active/model-evaluation-queue.md#track-gpu-candidates-surface-qwen38-update))
- **For contrast, DFlash2's block length does not reverse under concurrency.** On the champion, n-max 8 (≡7) beats n4 at every in-flight level from 1 to 8 (SL-1; see [Speculative Decoding](speculative-decoding.md)). The two drafters answer this question differently. ([dflash2 handoff](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build))
- **Serving steps/s now has an estimate, not the exact counter.** `loop/serving.py` emits `aggregate_target_sample_steps_s_est` beside `aggregate_tok_s`, both per arm and as an A/A floor. It is reporting only, because the champion server does not export `n_draft_verif_steps` in `timings`. ([sub-gpu-prep](../progress/2026-09/2026-09-16-sub-gpu-prep.md))
- **The contention waiver now distinguishes lineup servers from foreign ones.** `_host_health_probe` now waives only llama processes whose `--port` is in `_expected_lineup_ports()`: the launch-manifest `PORT_MAP`, every `NUMA_CONFIG` instance, and `EMBEDDER_PORTS`. Any process on an undeclared port, or with no attributable port (llama-bench, llama-cli), stays in the gating attestation, and a blocker names its `pid (port)`. An unresolvable lineup waives nothing. The explicit-only GPU shadow lane (:18100) is deliberately excluded from the lineup. This landed in orchestrator merge `864c3b3b`. The contention suite passes 164 tests, and a mutation that restores the whole-class waiver fails 5 new tests. Live relevance: a read-only `ps` on 2026-09-16 showed a llama-server on `--port 18361`, which the old waiver would have hidden. ([shape-keyed-contention-gating](../handoffs/active/numa-placement-and-contention.md#track-shape-keyed-contention-gating))
- **`enumerate_feasible` warns on a stale matrix instead of refusing.** The feasibility model reads no measured cell, so it now warns and stamps `consumed_by_this_model: false`, while N-way enumeration still refuses (rc 2). The code had been in place since orchestrator `a517793c`. Two tests now pin the behaviour. ([shape-keyed-contention-gating](../handoffs/active/numa-placement-and-contention.md#track-shape-keyed-contention-gating))
- **NUMA P0-0 is resolved: the full instances are back in `stack_priors.yaml`.** They reappeared at orchestrator `7483d7fb`/`0d145f4f` (2026-08-21, "regen under production fleet mode (both)"). Main `92bbeb06` carries frontdoor 8070 full + 8080/8180 half, worker_general 8072 full + 8082/8182 half, and ingest_long_context 8085 full + 8185/8285 half. All 7 named tests pass (159 passed across the 5 files). The E8-era guard is left as it is: `ruling_op19_e8_chain_20260827` retires the chain, and re-pinning the guard to v9 would re-base a retired era, which only a human may do. The `tests/unit/test_e8*.py` suite reports 386 passed and 28 skipped. ([numa-topology-cutover](../handoffs/active/numa-placement-and-contention.md))
- **Two bulk-inference records were corrected.** K-MEM-1's Tulving Simple Recall is **0.5684** under scorer v2 (research `dcb769c1`, computed over the 366 `get=="all"` questions); the earlier **0.5530** was scorer v1 over all 456 questions, and it is superseded. Chronological Awareness is unchanged at 0.1593. The J14 DAR-6.5 swarm-fanout A/B has lost its dispatcher: `dispatch_swarm_fanout` / `src/swarm_fanout.py` were deleted in orchestrator `771348c8` (2026-06-16), so J14 must rebuild them first. ([bulk-inference-campaign](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign))
- **The 35B serving sweep is now in git.** The Qwen3.6-35B-A3B max-performance sweep (112.68 / 310.96 tok/s) moved from scratch into research `data/ak-champion-maxperf-35b-2026-09-08/` (`8c5a9652` + `1eb4a89b`), byte-identical to the scratch files, and every table value was recomputed and matched. **Correction to the 09-08 evening section's single-user figure:** the np=1 headline 112.676 is a **6-run median** (the mean of the middle pair, 112.39 and 112.96), not an observed run. The §6.2 1 → 2 step uses that n=6 row; measured against the n=3 batch instead, the step is +17.17%. ([champion-max-performance](../docs/design/champion-max-performance-20260908.md), [champion-aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate))
- **The benchmark-results dashboard's SQLite archive never existed.** The 2026-07-29 claim that `export_benchmark_artifact_sqlite.py` and `data/benchmark_artifacts.sqlite` exist is false: neither is on any ref. Only the JSON inventory (`data/benchmark_artifact_inventory.json`) is real. The Phase-2 box is reopened, with no successor task. ([benchmark-results-dashboard](../handoffs/completed/benchmark-results-dashboard-completed-through-2026-08-23.md))

### Open questions

- The same-window MTP n-max 4 vs 8 ABA at np≥2 has not been run.
- The retired `q*` nomenclature on half-sized instances is still open in the contention handoff.

### Sources

- [gpu-candidates-surface-qwen38-update.md](../handoffs/active/model-evaluation-queue.md#track-gpu-candidates-surface-qwen38-update): the INF-61 n-max 8 grid and the cross-session comparison.
- [dflash2-block-drafter-experimental-build.md](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build): SL-1 per-concurrency medians, used for the contrast.
- [2026-09-16-sub-gpu-prep.md](../progress/2026-09/2026-09-16-sub-gpu-prep.md): the serving steps/s estimator.
- [shape-keyed-contention-gating.md](../handoffs/active/numa-placement-and-contention.md#track-shape-keyed-contention-gating): the lineup-port waiver and the `enumerate_feasible` flip.
- [numa-topology-cutover-resume-20260730.md](../handoffs/active/numa-placement-and-contention.md): the P0-0 stack-priors resolution and the E8 guard ruling.
- [bulk-inference-campaign.md](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign): the K-MEM-1 scorer-v2 correction and the J14 dispatcher deletion.
- [champion-max-performance-20260908.md](../docs/design/champion-max-performance-20260908.md): 35B artifact promotion and the n=6 median note.
- [autokernel-champion-aggregate.md](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate): the HEAD-4 closure.
- [benchmark-results-dashboard-completed-through-2026-08-23.md](../handoffs/completed/benchmark-results-dashboard-completed-through-2026-08-23.md): the SQLite correction note.

## Compiled Update — 2026-09-14: an enrolled production alias is a SERVING RECIPE, not a model handle

**Confidence: verified** from the enrolled export and the campaign's retained configuration; compiled from a
parallel session's coordination sources, and nothing here is a performance claim.

The registry planes recorded below make an alias resolvable, and that resolvability is exactly what makes
name-matching dangerous across a campaign boundary. The enrolled production alias **`architect_general@8083`
serves native MTP at np=2**; the historical GPU research gate for the same model family was **DFlash2 at
np=4**. Resolving "the same model" by alias therefore silently changes the **drafter, the concurrency and the
gate protocol** at once — three axes, none of them named in the alias, each independently sufficient to make
two rows non-comparable.

**The rule: resolve the intended workflow from the campaign's retained configuration, never from a name
match.** An alias names what production is serving *now*; a research recipe names what was measured *then*,
and an alias that still resolves is not evidence the two are the same recipe. This is the serving-plane
instance of the measurement-pin rule on [Benchmark Methodology](benchmark-methodology.md) — an identity that
still resolves is not an identity that was measured.

Sources: [`autokernel-concurrent-target-coordination.md`](../handoffs/active/autokernel-loop.md#track-autokernel-concurrent-target-coordination)
(§10, the alias/recipe trap),
[`progress/2026-09/2026-09-14-autokernel-concurrency-plan.md`](../progress/2026-09/2026-09-14-autokernel-concurrency-plan.md),
and the research checkout pin `5ac7b7e47c52f6fe8ce2db4aca99679374d0652f`. Note the handoff that carries it is
**PROPOSED and review-gated** — its CTC task list, acceptance table and seam inventory are not compiled here,
and it explicitly authorizes no implementation or hardware launch.

## Compiled Update — 2026-09-09: GLM-5.3-Flash text/native-MTP qualification and the three rejected follow-on levers

**Confidence: verified for the tested CPU candidate and recorded artifact; experimental for serving adoption.** Production and the measured AutoKernel champion remain unchanged.

### The model now loads as its actual hybrid architecture

The private candidate implements text-only `glm5next`/`glm5-next` loading and the embedded one-block NextN drafter. The local artifact is the six-shard, 199,707,321,347-byte **UD-Q4_K_XL** distribution, but that label does not mean every tensor is Q4_K: routed experts use K-quants while mHC mixers, indexer projections and gates, KDA projections, MLA low-rank projections, and NextN tensors include Q8_0. Performance findings must therefore name the exact artifact and active tensor family instead of calling the model “Q4” or “Q8.” Its graph is also hybrid: 34 KDA recurrent blocks, 11 MLA/DSA blocks, four mHC streams, 288 routed experts with top-8 selection, one shared expert, and the NextN block.

The loader accepts both architecture spellings and metadata prefixes, supplies the official true defaults for absent index-share and tail-selection keys, and falls back from missing NextN embedding/head tensors to the trunk embedding/output tensors. These are compatibility rules for the immutable local shards; no header rewrite or vision port is involved.

### Native MTP is exact at the validated depth and phase boundary

Depth-3 native MTP uses `--spec-type draft-mtp` with no separate draft model. `LLAMA_SPEC_EXACT=row` preserves prompt and ordinary-decode arithmetic while enabling row-exact CPU math only for identified target-verification batches. The real-model phase gate passes six exact comparisons, including split 22+4 prefill, reject/replay, and off→on→off context reuse. Both architecture aliases pass 12 rollback cases, state restore, pool/chunk checks, and the long-prefill export contract: a logical decode split across ubatches exports no invalid rectangular selector, and the following single-row draft decode exports a fresh selection. Final 512-token MTP trajectories include actual accepted and rejected drafts and match their plain references exactly.

This exactness claim is bounded to the tested depth-3, single-slot CPU recipe. Depth 2 diverged in its long-prompt control, and multi-slot serving, broader context lengths, HIP execution, and natural-EOS parity remain outside this qualification.

### Profiling produced no additional retained performance lever

The follow-on round tested exact multirow K-quant expert reuse, exact batched dense-Q8 verification, and graph-worker scheduling. Operator and micro gates showed the intended branches could be exact, but the expert full-model screen and balanced Q8 repeats did not establish a gain; both experiments remain disabled. The scheduling audit also corrected a concrete diagnosis error: the 34 large recurrent-state copies are contiguous and already use the existing 48-worker block-copy path. The proposed outer-row branch reached unrelated `[3,8192,1,1]` copies that were already row-parallel. Its 2.52× synthetic padded-copy microbenchmark therefore did not describe the model route, and the experiment was removed in `f8e2668b6`.

The retained work is the GLM enablement and exact phase-scoped MTP/Q8-prefill recipe. This three-lever round produced no additional retained decode optimization.

### Champion admission is held on CPU performance

The champion-descended `c463f601b` candidate passed the fresh alias, rollback/replay, recurrent-state, long-export and real-phase fixtures. Its 31 plain/native-MTP CPU trajectory pairs are token-exact, with 5,419 accepted and 2,949 verified rejected draft tokens. The matched historical-harness Qwen3.8-27B DFlash2 GPU sanity measured 79.5987 tok/s versus the prior 79.2453 median with residency proven; this is a no-slowdown observation, not a speedup claim.

Through the original Flash-Next CPU harness, c463 native MTP measured 32.1526 tok/s versus the historical 43.2807 mean (−25.71%) (`bin-r1 10303 vs ef81196d5` two-commit instrumentation delta, hot harness, retired `IQ4_XS-uniform`). Outputs and draft counters match and the original host screens passed. This single candidate launch against historical observations is not a paired causal estimate, but it leaves the performance acceptance condition unsatisfied. Champion `ef81196d5` and frozen production remain unchanged.

The completed work was seeded into AutoKernel as four cross-epoch `measured_null` records under campaign `ak-external-glm53-core-20260909`, with a live planner inbox pointer. Four initial inserts and zero duplicate inserts were verified, and all four records were independently retrieved. These preserve the source, recipes, evidence and unsuccessful experiments for future work; they do not advance the champion. The existing `VB-GLM53-MTP` task owns prospective producer-time measurement wiring; these external memory records are not retrofitted into decision-grade ClaimTuples. See the [memory seed receipt](../docs/reference/models/glm53-autokernel-memory-seed-20260909.md).

### Source References (2026-09-09, GLM-5.3-Flash)

- [AutoKernel memory seed receipt](../docs/reference/models/glm53-autokernel-memory-seed-20260909.md) — four nonaccepted records, artifact hashes, retrieval and idempotence checks.

- [`glm53-flash-support-audit-20260908.md`](../docs/reference/models/glm53-flash-support-audit-20260908.md) — pinned upstream/base identities, exact six-shard hybrid layout, mixed tensor types, alias/default requirements, and original validation contract.
- [`glm53-cpu-optimization-20260908.md`](../docs/reference/models/glm53-cpu-optimization-20260908.md) — phase-scoped row-exact implementation, native-MTP recipe, correctness gates, candidate observations, and bounded quality limits.
- [`glm53-cpu-worker-audit-20260909.md`](../docs/reference/models/glm53-cpu-worker-audit-20260909.md) — node-level CPU evidence and the corrected recurrent-copy route analysis.
- [`glm53-flash-evaluation.md`](../handoffs/completed/glm53-flash-evaluation.md) — INF-69, closed 2026-09-22 when the subject was deleted (DSA/role-fit gates never ran; successor INF-77 [`deepseek-v41-flash-evaluation.md`](../handoffs/active/deepseek-v41-flash-evaluation.md)); completed expert/Q8/scheduling decisions.
- [`glm53-autokernel-handoff.md`](../docs/reference/models/glm53-autokernel-handoff.md) — exact private-fork branch boundary, champion ancestry, retained recipe, rejected experiments, and mandatory fold gates.
- [`2026-09-09-glm53-cpu-optimization.md`](../progress/2026-09/2026-09-09-glm53-cpu-optimization.md) — executed gates, exact final regression evidence, rejected experiments, and immutable candidate identities.

## Compiled Update — 2026-09-08 (evening): a second headline model — Qwen3.6-35B-A3B at 112.68 tok/s single user / 310.96 aggregate, unsaturated at 16 slots

**Confidence: verified.** 24 launches on an idle host, 19:37:30–20:14:00Z, GPU residency **`proven` 24/24** (2,952 samples), sclk flat 1700 MHz at every point. Unit: **LAUNCH** — a fresh `llama-server` per sample, as `FLOOR-UNIT-1` requires.

Champion `ef81196d5`, MI210 gfx90a, recipe `qwen3.6-35b-a3b-q8-gpu-mtp` (research `c3e362a1`), **MTP self-drafting with no separate drafter**, `draft_n_max=4`, only `np` varied.

| slots (`np`) | aggregate tok/s | per slot | p95 dev | peak VRAM | launches |
|---:|---:|---:|---:|---:|---:|
| **1** | **112.676** | 112.676 | **2.696%** | 36.61 GiB | **6** |
| 2 | 130.540 | 65.270 | 1.378% | 36.90 GiB | 3 |
| 4 | 189.575 | 47.394 | 1.128% | 37.50 GiB | 3 |
| 8 | 242.755 | 30.344 | 1.226% | 38.78 GiB | 3 |
| 12 | 268.120 | 22.343 | 1.877% | 40.16 GiB | 3 |
| **16** | **310.958** | 19.435 | 2.530% | 41.37 GiB | 3 |

### 310.96 tok/s is the HIGHEST MEASURED POINT, not a ceiling

Marginal aggregate gain per step: +15.85% (1→2), +45.22% (2→4), **+28.05%** (4→8), +10.45% (8→12), **+15.98%** (12→16). The last step is the **second largest of the six** — the decay is not even monotonic, which is not itself a claim at p95 deviations of 1.9–2.5%, but is nowhere near the flattening that would license calling `np=16` a peak. Memory is not the binding constraint either: **41.4 of the card's 64 GiB**, growing ~1.2 GiB per doubling above np=4. `np=24` and `np=32` were offered and the operator declined; the gap is a **recorded decision** (HEAD-3), not an oversight. **Never quote 310.96 as a maximum.**

### The operating point is PER MODEL, and the difference is structural

| | Qwen3.8-27B (dense, DFlash2) | Qwen3.6-35B-A3B (MoE, MTP) |
|---|---|---|
| curve | **turns over at 4→8** — +6.8% aggregate for ~half the per-user rate | **still climbing at 16** — +16.0% on the last step |
| recommended `np` | **4** — 93.7% of peak, ~42 tok/s per user | **16 of what was measured** — 311 aggregate, ~19 tok/s per user |
| single user | 79.245 tok/s (p95 dev 0.44%) | 112.676 tok/s (p95 dev 2.70%) |
| best aggregate | 179.122 at np=8 | 310.958 at np=16 |

A dense model saturates the memory system early, so extra slots stop buying throughput; an MoE at low batch is not bandwidth-saturated, so extra concurrent tokens route into expert reads that are already being paid for. **Do not carry one model's `np` recommendation to another architecture** — the shape of the curve, not a tuning preference, is what sets it. If per-user responsiveness is the requirement, the 35B's own `np=4` (47.4 tok/s per slot, 189.6 aggregate) beats the 27B's `np=1`.

### The 35B's single-slot dispersion is a PROPERTY of the model

2.350% p95 dev at n=3 → **2.696% at n=6**: doubling the sample made it slightly *wider*, not tighter. Against the 27B's **0.44%** at the same slot count on the same GPU in the same window — a **6.1× difference**. Every single-user headline for this model must carry that ~2.7% between-launch dispersion; implying 27B-grade ±0.5% precision here is a `FLOOR-UNIT-1` violation.

### Source References (2026-09-08, evening — the 35B sweep)

- [`champion-max-performance-20260908.md`](../docs/design/champion-max-performance-20260908.md) — the canonical citable artifact; §6 is the 35B sweep (per-point `recipe_hash`, residency, exact conditions), §7 the architecture explanation.
- [`autokernel-champion-aggregate.md`](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate) — both headline models in one place; HEAD-2/HEAD-3/HEAD-4 and MTP-27B-1.
- [`autokernel-unified-surface-program.md`](../handoffs/active/autokernel-loop.md#track-autokernel-unified-surface-program) — INF-73 U3: the recipe-expressiveness pattern and U3-EXPRESS.
- [`2026-09-08-ak-rebuild-20260828.md`](../progress/2026-09/2026-09-08-ak-rebuild-20260828.md) — the session log with the raw-artifact paths.

## Compiled Update — 2026-09-08 (pm): the champion's measured serving ceiling — 79.25 tok/s single user, 179.12 aggregate — and why np=4 is the operating point

**Confidence: verified** — 12 launches (3 per point), one window, idle exclusive host, **GPU residency
`proven` on every launch** (sampled DURING each run, not inferred). Canonical artifact:
[`docs/design/champion-max-performance-20260908.md`](../docs/design/champion-max-performance-20260908.md) —
cite that, do not re-derive.

Qwen3.8-27B-Q8_0 on MI210 (gfx90a), champion `ef81196d5`, DFlash2 drafter, canonical serving recipe
`qwen3.8-27b-q8-gpu-dflash2-np4` with **only `np` varied**. Unit: **LAUNCH** — every spread figure is
between-launch, a fresh `llama-server` per sample.

| slots (`np`) | aggregate tok/s | per slot | p95 dev over 3 launches | peak VRAM |
|---:|---:|---:|---:|---:|
| **1** | **79.25** | 79.25 | **0.44%** | 33.09 GiB |
| 2 | 109.41 | 54.70 | 1.60% | 34.46 GiB |
| 4 | 167.76 | 41.94 | 3.33% | 37.67 GiB |
| **8** | **179.12** | 22.39 | 1.82% | 43.05 GiB |

### The concurrency curve turns over hard between 4 and 8 slots

**+6.77% aggregate throughput for ~47% of the per-user rate.** np=4 delivers **93.7% of peak aggregate** while
each user still sees ~42 tok/s; np=8 buys the last 6% by halving the individual experience. The canonical
recipe is already np=4, so this **confirms the standing operating point** rather than changing it — which is
the useful kind of result to have measured, because the choice was previously made without this curve.

The general shape, worth carrying to any future serving-capacity question on this class of hardware: **on a
speculative-decoding serving path, aggregate throughput saturates well before the slot count does.** Scaling
slots past the knee converts per-user latency into a shrinking throughput increment. Choose the operating point
from the *pair* (aggregate, per-slot), never from the aggregate maximum alone.

### Dispersion grows with concurrency — a gated reading at the operating point needs more launches

Between-launch `p95_dev` rises **0.44% → 1.60% → 3.33%** across np = 1 → 2 → 4: a **7.6× widening** by the
operating point. Practical consequence: a single launch at np=1 is a nearly exact reading, and a single launch
at np=4 is not. Anything gated at the serving operating point must state its `n` — see
[benchmark-methodology](benchmark-methodology.md) for why a floor from n=10 on a tail statistic cannot gate.

One caveat kept rather than smoothed: at np=8 the residency sampler reported `clock_stable: false` (sclk dipped
to 1695 MHz against a flat 1700 elsewhere). A 0.3% clock excursion cannot explain a 6.8% throughput difference,
so the operating-point conclusion is unaffected — but np=8 is the one row not taken at a flat clock.

### Residency is now PROVEN on the serving path, not assumed (R23-60)

Until 2026-09-08 the serving path **sampled no residency at all**, so every serving number the campaign had
taken was un-proven as GPU-resident — a missing proof rather than a suspected defect, and one that **cannot be
filled retroactively**: a residency tuple invented on read claims warrant the original run never captured.
Fixed the same day (research `f00d78be`): `serving.py` now samples across each launch via
`residency.Sampler`, records the window it covers, and **refuses a launch measured non-resident**. Both this
sweep and the 48-launch R23-58 experiment carry `status: proven` on every launch.

Standing rule this closes on the serving path: *"I invoked the HIP build" is not evidence of a HIP run, and
`ldd` cannot prove one* — llama.cpp **dlopens** `libggml-hip.so`, so the executable shows zero HIP linkage
either way. Proof is non-zero VRAM sampled **during** the run plus the KFD process count.

### Source References

- [champion-max-performance-20260908.md](../docs/design/champion-max-performance-20260908.md) — the canonical table, exact recipe, build digests, per-point `recipe_hash` and residency evidence
- [autokernel-champion-aggregate.md](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate) — the headline as booked, and why no production ratio accompanies it
- [autokernel-rebuild-program.md](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program) — R23-60 (serving-path residency proof) and R23-61 (floor sizing at the operating point)

## Compiled Update — 2026-09-08: Qwen3.8-Flash-Next-FP8 is NO LONGER ON DISK — INF-63 is blocked, and the Qwen fleet census opens the offload question

**Confidence: verified** — artifact absence verified against the path 2026-08-31; census from GGUF metadata keys and tensor patterns (`intake-1328#record`). **The 2026-08-27 acquisition section below is superseded on its central fact.**

### Correction to the 08-27 record: the artifact was deleted, and re-acquisition is disk-gated

The 08-28 `rm -rf` incident (progress 08-28) deleted `models/Qwen3.8-Flash-Next-FP8/` AFTER this page's 08-27 verification; the path verifies absent 2026-08-31. The INF-63 evaluation is **BLOCKED**. The 08-27 section below remains the integrity-verified acquisition record (payload 185,563,783,823 bytes / 145 files / 131 safetensors shards; ModelScope revision `f88480ebce48…`, checksum-identical HF weight pin `bcd9f01d…`) — but nothing of it is loadable today. Re-acquisition (~185 GB) is gated on disk headroom (98% full at the incident) and the open re-download-vs-park checkbox; the backend-qualification scope, the coherence-smoke plan, and the final GO/WAIT/KILL verdict definition are unchanged and parked with the artifact.

### The Qwen fleet census (2026-09-07): all three Qwen MoE families carry a gated shared expert

INF-63's stage-1 premise that Qwen is "group 1" (no shared experts) is FALSE. Qwen3.6-35B-A3B (qwen35moe, 256/8 + 1, 40 blocks), Qwen3.8-Flash-Next (qwen4exp, 512/10 + 1, 48 blocks) and Qwen3-Next-80B (qwen3next, 512/10 + 1) all carry a **gated shared expert** — metadata keys and tensor patterns recorded in `intake-1328#record` (`intake-1328#03`). Consequences for this fleet: the offload/caching question is OPEN because nothing on this axis has been measured here — NOT because the architecture is favourable — and the shared expert is resident by definition and enters no ρ budget. The routing-tap instrument (INF-72, compiled on [MoE Optimization](moe-optimization.md)) is what closes the axis with a local number; its port has a qwen4exp coverage gap on v9, noted there. Cross-ref [gpu-acceleration-path.md](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path).

### GPU-path state changes

- **HIP offload-mode compatibility has its first independent AMD measurement**: the `-ot "exps=CPU"`-style offload mode runs on HIP (`CUDA0` → `HIP0`): Gemma-4-26B-A4B on an RX 9060 XT at **62–73 tok/s vs `--n-cpu-moe` 15.0** — an external observation (llama.cpp b10630; PCIe latency the bottleneck, not CPU compute speed), recorded via `intake-1343#03` in [gpu-acceleration-path.md](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path). The closed-form miss-split framing that this path used to be justified with was overturned 09-07 — `T*(q*) = mS/B_H` means a split is worth zero latency and pays only in residency (compiled on [MoE Optimization](moe-optimization.md)) — so the datum stands as a HIP-compatibility fact, not a speed expectation for a split.
- DFlash2 experimental posture is unchanged; the serving-gate protocol updates (steps/s metric, n-max × p-min sweep, sustained-C8 cell) are compiled on [Speculative Decoding](speculative-decoding.md).

### Source References (2026-09-08, Qwen3.8-Flash-Next-FP8 state)

- [`qwen38-flash-next-fp8-evaluation.md`](../handoffs/completed/qwen38-flash-next-fp8-evaluation.md) — BLOCKED status, artifact-deletion correction, the census half, and the re-acquisition checkbox.
- [`gpu-acceleration-path.md`](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path) — the 2026-09-07 HIP-offload measurement and the miss-split overturn record.
- [`moe-routing-tap-and-locality-measurement.md`](../handoffs/active/cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement) — the qwen4exp v9-coverage gap the tap port must close.

## Compiled Update — 2026-09-01: GLM-MoE-DSA is dense-mask on this fork, GLM-5.2 is KILLED, and a requant A/B fixed how a CPU headline is denominated

**Confidence: verified** — the DSA classification and top-k semantics are executed-probe results on the
current-source GLM wiring; the GLM-5.2 KILL and GLM-5.3-Flash retarget are operator rulings (OP-8);
the qwen4exp A/B numbers are clean-window llama-bench observations (build 10151 @ `7cdd7c97b`), ratified
as a baseline (OP-32) but not as a serving change.

### The Lightning-Indexer DSA path engages but does not save compute — `DSA-DENSE-MASK`

GLM-5.2 (754B `glm_moe_dsa`, UD-IQ2_M ~239 GB) was wired into the fork's generic DeepSeek32 DSA cache
and graph (experimental-v7 `3dee86a5a`: `LLM_ARCH_GLM_DSA` → `llama_kv_cache_dsa`, DeepSeek32 DSA graph,
forced indexer Hadamard tensors). Runtime classification is **`DSA-DENSE-MASK`**: the Lightning Indexer
and top-k selection compute, and the caches engage, but `build_attn` constructs `kq_mask_top_k` over the
**full** KV length and `build_attn_mha` runs over full cached K/V — no sparse gather. Prompt throughput
still scales with KV (fixed `indexer_top_k=32`: 23.81 → 21.04 → 17.28 t/s as prompt grows 2.9K → 5.9K →
11.9K). **`Lightning Indexer enabled` in a log is a backend-capability signal, not proof of sparse
final-attention** — the vendor 1M-context claim carries no local sparse-compute value until a real
top-k-gathered attention path lands and passes profiling. Long-context CPU throughput is BW-bound and low
(true >64K probe: prefill ~6.8 t/s, decode ~1.2 t/s).

### `indexer_top_k` is a correctness knob, not a quality dial — an under-sized cap corrupts output

`indexer_top_k` is the final-attention KV-selection cap. Below the prompt length it silently corrupts
generation: `top_k=2048` passes exact-output at ~2.05K prompt tokens but fails at 2168/3045/12043;
dense-by-construction caps recover (`4096` through ~3K, `16384` at ~12K). The safe policy observed was
**next-power-of-two ≥ prompt tokens**. Every GLM quality/throughput claim must be recorded with its
`(prompt tokens, chosen indexer_top_k)` pair, or it is unattributable.

### Disposition: GLM-5.2 KILLED; findings inherited by GLM-5.3-Flash (`glm5next`)

The reviewer-capability evaluation never reached role admission: repaired synthetic GC-1/2/3 smokes passed
as observations only, but the near-miss corpus stayed quality-blocked (parse 0%, FR 50–75% under a binary
approve/reject schema) — the residual blocker is reviewer policy/calibration, not schema. Expert routing
was near-uniform globally (top-32 = 17.1%, entropy 0.996) with only moderate layer-local hot sets, so
hot-expert GPU offload / REAP is **not** justified. Operator ruled **KILL** 2026-08-31 (OP-8: "we have
GLM-5.3-Flash to test"); the 223 GB artifact was deleted and ledgered. The transferable findings —
DSA-DENSE-MASK, the `indexer_top_k` cap semantics, the inert NextN/MTP stub (native port ≈ Qwen-style
tail-tensor load + a `DECODER_MTP` graph, not a flag flip), and the wiring precedent `3dee86a5a` — carry
forward to **GLM-5.3-Flash**, a **new `glm5next` arch** (288×10B experts, same Lightning-Indexer DSA family
plus a new `kpool` field, `nextn_predict_layers` present). Each inherited finding must be **re-verified
against `glm5next`** — its `kpool`/top-k thresholds are not assumed to match 5.2 — and the first gate is an
arch-support audit: production v9 is frozen pre-arch, so no tree here is yet known to load `glm5next`.

### qwen4exp uniform-IQ4_XS baseline control: the type-mix, not the bit-width, sets the CPU decode rate

An A/B on Qwen3.8-Flash-Next (qwen4exp) requantized the served **UD-IQ4_XS** file to a **uniform IQ4_XS**
artifact and benched both on one binary/session (canonical NUMA recipe: `--interleave=all`, `-mmp 0`, OMP
stack, t48/t64, r5). Uniform was materially faster — **+15.2% / +10.5% decode, +23–32% prefill** (t48 tg128
10.52 vs 9.13 t/s) — because the UD mix's experts are a dequant-heavy IQ3_S×94 + IQ4_NL×43 + Q8_0×5 blend on
the IQK decode path, while uniform IQ4_XS (type 14) is the fast path. A bonus finding: the documented UD
13.46 t/s record does **not** reproduce on the current box (9.13 clean; `-fa 1` refuted as the cause).

Operator ratified **OP-32 option B**: serving stays on UD (imatrix pedigree, quality-verified), and the
uniform artifact becomes the **required comparison baseline** for qwen4exp CPU-kernel work — so any
"UD → X t/s" fused-decoder headline must re-anchor to the uniform number, and a ~15% artifact-level gain can
no longer be banked as kernel work. The generalizable rule this produced (now in `MEASUREMENT_POLICY.md`):
**an absolute headline is the SERVED artifact's number** (a faster unserved artifact is named as *available
headroom*, never the headline), **while a delta is measured with the artifact held identical on both arms**
(quoting a delta against a needlessly slow artifact credits the artifact gap to the work). The uniform file
is a labeled SPEED CONTROL — quant-from-quant off the imatrix UD source, valid for the type-mix speed
comparison but not quality-representative.

### Source References (2026-09-01 GLM + qwen4exp)

- [`glm53-flash-evaluation.md`](../handoffs/completed/glm53-flash-evaluation.md) — the `glm5next` artifact
  identity, the five inherited GLM-MoE-DSA findings with the re-verify-before-relying contract, and the
  T0 arch-support-audit gate (INF-69).
- [`glm51-reap-cpu-evaluation.md`](../handoffs/completed/glm51-reap-cpu-evaluation.md) — the GLM-5.2
  evidence record: DSA wiring `3dee86a5a`, the DSA-DENSE-MASK runtime classification, the `indexer_top_k`
  cap sweep, the reviewer-capability probes, the near-uniform expert-routing signal, and the KILL ruling.
- [`qwen4exp-uniform-iq4xs-baseline-control.md`](../handoffs/completed/qwen4exp-uniform-iq4xs-baseline-control.md)
  — the A/B table, the UD type-mix decomposition, the 13.46 non-reproduction, and the OP-32 option-B
  ratification (INF-68).
- [`progress/2026-08/2026-08-31-inf68-baseline-control.md`](../progress/2026-08/2026-08-31-inf68-baseline-control.md)
  — the clean-window measurement record for the qwen4exp A/B.

## Compiled Update — 2026-08-25: the overlap story is complete — re-place when possible, refuse when not — and the NUMA derived-priors regression from 2026-08-11 is closed

**Confidence: verified** — the seam probe ran in an operator-granted clean window (2026-08-24); test
counts are executed-suite results; the P0-1 closure is the owning handoff's recorded state.

### The seam where re-placement cannot help now refuses instead of co-placing (ROUTE-A1 thread, 2026-08-24 clean-window re-run)

The 06:48Z smoke established the first half of the overlap story: forced eval_batch requests are
RE-PLACED onto a disjoint instance whenever one exists (3/3 disjoint admits, 0/5 queue-expected —
the overlap-queue mechanism does not exist in the fleet layer). The 11:46Z clean-window re-run
established the second half. Control: no holds → forced frontdoor probe admits in **1.4s**
(`decision=allow idx=0`). With q0,q1 (ingest anchor) + q2,q3 (frontdoor busy) held, all three forced
probes (frontdoor, worker_general, ingest_long_context) return **504 at exactly the 45s queue
budget** (`error_detail="[ERROR: placement timeout role=frontdoor reason=placement_topology_overlap_timeout holders=[0, 2] after 45.0s]"`).

**The never-co-place invariant holds at the gate level**: the fleet layer avoids overlap by
re-placement when possible and refuses (queues to timeout) when every candidate overlaps a held
region. The standing smoke was restated to judge the observed placement — `--expectation
{replacement|seam}` (default `replacement`; `CO-PLACEMENT` is always a failure), 53 tests green.
Cosmetic residue only: the ingest probe's error_detail echoed `role=worker_general` (stale variable
in the message), worth a one-line fix. The Step-2 flag-on decision remains an operator
re-specification (pin the placement machine vs re-state the expectation).

### NUMA P0-1 CLOSED 2026-08-24 — the derived-priors full-instance drop is resolved

The 2026-08-11 compiled IN-PROGRESS item (the region-lock regression recurring one layer downstream:
`derived/stack_priors.yaml` dropped the `NUMA_FULL` instances for frontdoor 8070 / worker_general
8072 / ingest_long_context 8085) is **closed**: `derived/stack_priors.yaml` now records
8070/8080/8180 with `cpu_shape_class: full`; `PROMOTION_GATE_TARGETS` is **196 passed / 0 failed**;
the full `tests/unit` suite is **16 failed / 12526 passed / 69 skipped / 6 xfailed** after three
fixture-side fixes (gate-fixture `waited_s`/`blocking_roles` fields in `test_dispatch_cross_role_placement.py`
and `test_inference_mixin.py`; the SS-BENCH-GATE-c placement `ps` subprocess counted in
`test_model_server_coverage.py`). The 16 remaining failures are all the E8-era frozen-kernel guard
(documented operator decision, untouched by design) plus same-class derived-priors expectations —
**none are the new-topology breakage this row exists to fix. No source code was modified.** The
2026-08-11 standing falsifiable prediction held: the gate tests went green with zero test edits.

### Source References (2026-08-25)

- [shape-keyed-contention-gating.md](../handoffs/active/numa-placement-and-contention.md#track-shape-keyed-contention-gating) — the seam verification (45s budget vs 1.4s control), the OP-21 second-pass pooling note, and the standing-smoke restatement.
- [numa-topology-cutover-resume-20260730.md](../handoffs/active/numa-placement-and-contention.md) — P0-1 CLOSED 2026-08-24 (derived priors record `cpu_shape_class: full`; suite counts; E8-era residual classification).
- [progress 2026-08-25-unattributed.md](../progress/2026-08/2026-08-25-unattributed.md) — the N25/P0-1 closure record (three fixture-side fixes, 19 → 16 failed, no source changes).
- [progress 2026-08-23-unattributed.md](../progress/2026-08/2026-08-23-unattributed.md) — the ROUTE-A1 smoke + bridge record this section extends.

## Compiled Update — 2026-08-24: the overlap-queue premise was falsified by ROUTE-A1 — the live fleet layer has no queue for overlapping placements

Sources: `handoffs/active/numa-placement-and-contention.md`,
`progress/2026-08/2026-08-23-unattributed.md` (ROUTE-A1 section).

- **The Step-2 overlap-queue mechanism does not exist in the live fleet layer.** The operator-granted
  ROUTE-A1 step-2 smoke (2026-08-24T06:48Z, quiet host, anchor held via `region-lock run`) ran 8
  probes: 3/3 disjoint admit-expected ADMITTED correctly, **0/5 overlapping queue-expected queued**
  (all admitted). Measured cause: the placement machine RE-PLACES forced eval_batch requests onto the
  disjoint instance (`candidate_topology_idx=2` observed) and the gate allows with reason "all pairs
  + n-way allow" (frontdoor+ingest pair = borderline → gate-allow). The queuing Step 2 was built to
  verify does not exist. Ledger DONE_PASS; RTG-35 re-pointed to the operator re-specification
  decision. [progress/2026-08/2026-08-23-unattributed.md, shape-keyed-contention-gating.md]
- **The same grant's bridge work hardened the spawn layer.** `_verify_anchor_held` (read-only
  `active_region_holders()` scan) + `_verify_probe_signal` (refuses structurally-unobtainable plans)
  landed behind the smoke; SS-BENCH-GATE-c guarded the ONE API-runtime spawn site
  (`worker_pool._start_worker` via `api_enforce_placement`, bench-live → pins to `host_cores −
  claim` or refuses) plus `LlamaCppBackend`/`LlamaOCRWorker` per-request spawns (503 on refusal).
  Quiet paths byte-identical. [progress/2026-08/2026-08-23-unattributed.md]

## Compiled Update — 2026-08-22: four lifecycle defects from one pilot deployment — all the same shape

Sources: `handoffs/completed/mi210-serving-program.md` (Q38-T6),
`handoffs/active/harness-program.md` (CT-DEPLOY),
`progress/2026-08/2026-08-22-research-intake.md`.

Deploying one launcher flag surfaced four independent lifecycle defects, every one a variant of
*"a mode/config surface that silently does something other than asked"*:

1. **The launcher never reads `ORCHESTRATOR_STACK_NUMA_MODE`** — mode is argv-only, and the
   cold-start fallback is hardcoded `"quarter"` (`stack_commands.py:1588`, pre-dating the
   2026-07-30 half-fleet ratification). An unflagged cold start silently drops all three full
   instances. Fix filed as Q38-T6; recovery: `start --only <roles> --numa-mode both`.
2. **The additive-promotion gate deadlocks on itself**: its launch view follows the REALIZED
   fleet mode, so from a sub-full fleet it flags the full ports it is being asked to start —
   mirror image of the clean-shell/mode-full artifact from 2026-08-21. Recovery: the per-server
   `reload` path (gate-free).
3. **`reload server_<port>` matched no dispatch branch, restarted nothing, and returned 0** —
   silent vacuous success; sub-full instances were structurally unreachable by reload and the
   only symptom was config-vs-live drift. Fixed (orchestrator `34ff6fcc`): manifest-table
   addressability + unknown components exit 1 + a full/half serving-flag parity test.
4. **A first mlock failure on the third 80B copy** (`Cannot allocate memory` at 281 GB locked
   fleet-wide) killed the launch silently behind an rc=0 reload; one retry succeeded. The
   both-mode triple-residency of the 80B is a standing capacity edge.

Standing rules these yield: **a lifecycle command that returns 0 must be verified by the live
surface it claims to have changed** (the vacuous reload is the third rc=0-lie in this program's
record); and **runtime attestation of declared-vs-live cmdlines** (added with the plumbing) is the
detector that catches every one of these — the first fully-green check including attestation
landed 2026-08-22 after the fixes.

## Compiled Update — 2026-08-22: four lifecycle defects from one pilot deployment — all the same shape

Sources: `handoffs/completed/mi210-serving-program.md` (Q38-T6),
`handoffs/active/harness-program.md` (CT-DEPLOY),
`progress/2026-08/2026-08-22-research-intake.md`.

Deploying one launcher flag surfaced four independent lifecycle defects, every one a variant of
*"a mode/config surface that silently does something other than asked"*:

1. **The launcher never reads `ORCHESTRATOR_STACK_NUMA_MODE`** — mode is argv-only, and the
   cold-start fallback is hardcoded `"quarter"` (`stack_commands.py:1588`, pre-dating the
   2026-07-30 half-fleet ratification). An unflagged cold start silently drops all three full
   instances. Fix filed as Q38-T6; recovery: `start --only <roles> --numa-mode both`.
2. **The additive-promotion gate deadlocks on itself**: its launch view follows the REALIZED
   fleet mode, so from a sub-full fleet it flags the full ports it is being asked to start —
   mirror image of the clean-shell/mode-full artifact from 2026-08-21. Recovery: the per-server
   `reload` path (gate-free).
3. **`reload server_<port>` matched no dispatch branch, restarted nothing, and returned 0** —
   silent vacuous success; sub-full instances were structurally unreachable by reload and the
   only symptom was config-vs-live drift. Fixed (orchestrator `34ff6fcc`): manifest-table
   addressability + unknown components exit 1 + a full/half serving-flag parity test.
4. **A first mlock failure on the third 80B copy** (`Cannot allocate memory` at 281 GB locked
   fleet-wide) killed the launch silently behind an rc=0 reload; one retry succeeded. The
   both-mode triple-residency of the 80B is a standing capacity edge.

Standing rules these yield: **a lifecycle command that returns 0 must be verified by the live
surface it claims to have changed** (the vacuous reload is the third rc=0-lie in this program's
record); and **runtime attestation of declared-vs-live cmdlines** (added with the plumbing) is the
detector that catches every one of these — the first fully-green check including attestation
landed 2026-08-22 after the fixes.

## Compiled Update — 2026-08-21: the registry has FOUR planes, and a swap is not live until the third one recompiles

Sources: `handoffs/completed/mi210-serving-program.md` (Q38-T2 + same-day correction),
`progress/2026-08/2026-08-21-research-intake.md`, ratification receipt
`artifacts/operator/ratify_qwen38_registry_swap_20260821.json`.

The 2026-08-20 Qwen3.8 swap was executed correctly in the true master and STILL would have served
Qwen3.6 at the next stack start, because the registry is a four-plane compile chain and only the
first plane was current:

1. **Master** — `epyc-inference-research/orchestration/model_registry.yaml` (11k lines, full
   record). The swap landed here (`b376dadd`). This is the only hand-edited plane.
2. **Lean** — `epyc-orchestrator/orchestration/model_registry.yaml`. **AUTO-GENERATED** — the
   banner at line 1 says so (`compile_lean`, `registry_compiler.py`), filtered to active roles,
   recompiled at every stack start on cache-key mismatch. Three separate audits in one day edited
   or audited this file believing it was the master; every one had read it from the middle.
3. **Derived** — `orchestration/derived/stack_priors.yaml`. Compiled FROM the master by
   `stack_change_pipeline.py update` — and **NOT recompiled at stack start**: the launcher reads it
   as-is (`orchestrator_stack.py:252-262`, `-m` from `requirements.model_path` :1062-1071). This is
   the plane that actually launches; it was nine days stale.
4. **Descriptors + operator summary** — compiled artifacts downstream of lean; a hand-edit there is
   discarded on the next recompile.

Operational rules this yields: **a model swap is complete when plane 3 verifies, not when plane 1
commits**; parity validation compares PORTS only (`stack_templates.py:303`) so a model divergence
between planes is silent; and the descriptor compile REMOVES a model when no live role references
it (the master row survives as rollback anchor) — an expected transition that needs
`--allow-descriptor-model-removal` plus an only-this-removal assertion, not a blanket flag. The
2026-08-21 ratification (`scripts/operator/ratify_qwen38_registry_swap_20260821.sh`) encodes all of
this; post-ratification the derived plane verifies Qwen3.8-27B-Q8_0 @ draft_max 8 on
architect_general. Known residue: `guard_all_surfaces` fails on pre-existing quarter-port drift
(frontdoor/worker/ingest `serving.ports` vs launch manifest, unchanged since 2026-03) — tracked as
Q38-T4, does not touch the swap surfaces.

## Compiled Update — 2026-08-20: the Qwen3.8 serving successor has a faster drafter candidate, not a deployment change

**Confidence: verified observation, explicitly nonpromotable.** The DFlash2 result is relevant because
Qwen3.8-27B is the guaranteed successor to the Qwen3.6-27B production variant, but the production
kernel and lineup remain unchanged.

The experimental DFlash2 build reached **70.0 decode t/s** at np1 against **55.2 t/s** for matched
MTP8 and **29.4 t/s** plain, with mean acceptance **0.62804** versus MTP's **0.48246**. This is the
right incumbent comparison: DFlash2's +26.81% over optimized MTP is materially stronger evidence than
its +138.10% over plain. The candidate was built from frozen-v9 ancestry in an isolated branch and
passed real CPU/GPU smoke; frozen production was not edited.

Serving adoption remains gated on the concurrency grid, exact greedy parity, and proof that the
DFlash2 block-verify workload reaches the intended optimized dispatch. The prospective measurement
hook must be integrated before the next grid so throughput and weighted acceptance are written with
the original claim, residency, build, model, protocol, and manifest identities. Historical np1 evidence
is immutable pre-hook evidence and must not be upgraded by a read-side reconstruction.

### Source References (2026-08-20 Qwen3.8 DFlash2 serving candidate)

- [Qwen3.8 replacement handoff](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — production-successor context and existing registry boundary.
- [DFlash2 experimental build handoff](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — matched metrics, build identity, and mandatory residual gates.
- [AutoKernel research loop](../handoffs/active/autokernel-loop.md#track-autokernel-research-loop) — governed `experimental_runtime` stage/receipt chain and nonpromotion boundary.
- [Root session progress](../progress/2026-08/2026-08-20-root.md) — exact branch, evidence hashes, cleanup, and carrier integration order.

## Compiled Update — 2026-08-18: the declined coding ladder ran — and the stale axis table got reconciled the right way

**Confidence: verified** — ladder figures are from the completed architect bench on the frozen v9
kernel (seeded temp 0.6, MTP, reasoning off), read from the handoff's populated rows; the SWE cell
is explicitly provisional and is quoted only with that label.

### The ladder: operator-declined, then operator-authorized — the cell's history stays visible

The 2026-08-14 decline ("quality will improve certainly") was later reversed by the operator ("both
rungs, proceed"), and the full ladder ran on the same recipe the candidates artifact already uses,
so the results slot directly into the row: **LCB-hard 52.8% (28/53) — tops the 27B class**;
**BCB-hard 31.1% (28/90) — ties stock 27B**; humaneval 96.3%; aime25 76.7 / gpqa-cot 81.3 /
mmlu_pro 56.7 / olympiad_hard 47.1. The handoff records the supersession explicitly rather than
overwriting the decline — an `operator-declined` cell is a state with a history, not a permanent
verdict, and the record shows authorization preceded the run (the bench was never silently re-run
past a standing decline).

### SWE-40 = 15/40 is provisional and understated, and the reason is the harness

19 of 40 agentic instances came back empty because the harness's `ACTION:` grammar parser did not
recognise the model's native `<tool_call><function=…>` tool-call grammar — a scoring artifact, not
model failure (the full mechanism is compiled on
[Benchmark Methodology](benchmark-methodology.md)). The parser fix is written and staged; the re-run
is parked on one named container-local blocker (the devcontainer's Docker socket is an orphaned
bind-mount whose inode was pinned across a host dockerd upgrade — the host and all 40 eval
containers are healthy). Until the merged re-run lands, 37.5% is a floor to be finalized, not a
result to rank with.

### The axis-table conflict below is resolved — and the resolution direction is the lesson

The 2026-08-16 update below flagged a standing source conflict: the candidate-surface handoff's axis
table still showed the retracted synthetic cells (`37.15 → 13.61`, "MTP HURTS at depth") as ✅
measured beneath a completion note retracting them. That is now reconciled: the table itself carries
the corrected flat-curve rows (~45 t/s single-stream 2k–32k, peak aggregate 157.3 t/s @ np8/2k) with
an explicit **RETRACTED — do not cite** block for the synthetic values. The reconciliation merge
deliberately took the rewritten-rows form over a union — a union would have preserved the retracted
✅ cells *beside* their retraction, and a ✅ cell gets quoted downstream without the paragraph that
withdraws it. Corrections must land in the cell being quoted, not in prose beneath it.

### Source References (2026-08-18 coding ladder)

- [`gpu-candidates-surface-qwen38-update.md`](../handoffs/active/model-evaluation-queue.md#track-gpu-candidates-surface-qwen38-update)
  — the "Coding ladder — WAS RUN" section with all rungs, the corrected axis table with its
  RETRACTED block, the 21-patches/19-empty split, and the parked re-run's exact next steps.
- [`qwen38-27b-replace-qwen36.md`](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — the arm's
  verified identity and throughput evidence the ladder rows sit beside.
- [`loop-owned-fleet-implementation.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-loop-owned-fleet-implementation) —
  the reconciliation-merge "instructive case" naming this exact table as why union is the worst
  outcome for a retraction.

## Compiled Update — 2026-08-16: a decode-vs-depth curve and an MTP workload gate, both manufactured by the prompt

**Confidence: verified** — every number below was measured on this host against the frozen v9 kernel
(`/mnt/raid0/llm/llama.cpp` @ `0db32c06e`, `llama-server --version` `10125`) on the single MI210, and
the retraction was made by the same workstream that produced the retracted numbers.

### The arm

`Qwen3.8-27B` was staged on release day (2026-08-14) as the successor to `Qwen3.6-27B-MTP-Q8_0`,
which is the primary model for **`architect_general` + `coder_escalation`** — both served from one
`:8083` MI210 process (ROCm0). Load smoke PASSes on the v9 HIP build
(`-ngl 999 -c 4096 --spec-type draft-mtp --spec-draft-n-max 4`): the model loads at **31.98 GB VRAM**,
generates coherently, and raises no op-fallback warnings.

**The MTP-sidecar assumption was wrong, and only header inspection caught it.** The plan assumed a
separate draft sidecar. `llama-gguf r` on the unsloth `Qwen3.8-27B-Q8_0.gguf` (29.05 GB) shows
`blk.64.nextn.*` tensors (`eh_proj` / `enorm` / `hnorm` / `shared_head_norm`) and
`qwen35.nextn_predict_layers` metadata — the same **embedded** self-draft layout as
Qwen3.6-27B-MTP-Q8_0. So `--spec-type draft-mtp` stays same-file self-draft and the registry's
`draft_model` is unchanged: a genuine like-for-like wiring swap. The ggml-org `mtp-*.gguf` (3.16 GB)
is a full layer-64 draft model (`attn` + `ffn` + `nextn`) built for the ggml-org base, which *strips*
MTP — redundant here, and downloaded only as a fallback. A "drop-in" claim is only as good as the
artifact inspection behind it; the assumed topology and the shipped topology differed.

### The retraction

The first throughput sweep (2026-08-14) used a **synthetic random-word prompt** and produced a clean,
plausible story that was entirely an artifact of the prompt:

| depth | synthetic sweep (RETRACTED) | real-prompt sweep (2026-08-15) |
|---|---|---|
| 512 | 37.15 t/s | — |
| 2k | 37.95 t/s | ~45 t/s |
| 8k | 22.22 t/s (plain 29.11, "MTP −23.7%") | ~45 t/s |
| 32k | 13.61 t/s (plain 21.65, "MTP −37.1%") | ~45 t/s |

The re-run on **real olympiadbench prompts** shows single-stream decode **flat at ~45 t/s across
2k–32k**, and MTP holding. Both artefacts died together: the monotone "KV-read-cost" decay curve
*and* the "MTP is net-negative on deep-RAG" workload gate it appeared to reproduce. Random-word
prompts destroy MTP draft acceptance, so a speculative arm benched on synthetic text measures the
prompt distribution, not the workload. This is the same failure mode as the retracted n-gram-drafter
`2.8×` (a warm-context self-copy artifact): **never characterise a speculative-decoding arm on
generated filler text.** The natural-prompt interactive single-shot figure, `47.57 t/s`, was never
affected and still stands.

*Standing source conflict, resolved here*: the candidate-surface handoff's axis table still lists the
synthetic `37.15 → 13.61` row and the MTP-hurts-at-depth cell as ✅ measured, while its own
2026-08-15 completion note retracts them. The real-prompt sweep supersedes; treat the axis table's
throughput/RAG/MTP cells as stale until that handoff is reconciled.

### Batched serving on the arm

- Prefill **pp512 = 727.29 ± 28.00 t/s** (`llama-bench -ngl 999 -nkvo 1 -p 512 -r 3`).
- 24-cell `np × depth` sweep on real prompts: single-stream flat ~45 t/s, **peak aggregate 157 t/s at
  `np=8`**.
- From the (otherwise retracted) synthetic sweep, the `np=4` @512 cell read ~20–23 t/s per request,
  ~80 t/s aggregate. Do **not** splice that against the 157 t/s figure to build a scaling curve —
  different prompt regimes, and the per-request half of the synthetic cell inherits the same
  acceptance defect.

**The accounting rule that makes any of this readable** (standing campaign policy, unchanged and
still binding): under concurrency the individual request t/s normally *drops* while aggregate batch
throughput *rises*, so every concurrent eval must record `speed_metric_mode`, `eval_concurrency`,
median per-request t/s, aggregate batch t/s, and eval wall time. For concurrent eval batches the
SafetyGate/Pareto `speed` objective is **aggregate batch t/s**, with raw median request t/s retained
as audit metadata — precisely so the planner does not read safe same-trial fan-out as a regression
while the per-instance slowdown stays visible for diagnostics. A run missing that metadata is
diagnostic-only quarantine, never a baseline mutation.

**`np` is a per-arm constant, not a stack default.** The campaign's remaining batched-decode item
(E1 / P-BENCH-3) is deliberately a *per-model* ladder `-np 1,2,4,8,16`, and the 2026-07-06 checkpoint
completed the `qwen36_q8_0` MoE ladder but interrupted the `qwen36_27b_q8` **dense-control** tail
after `np=1` to restore the stack cleanly — so the MoE-vs-dense concurrency comparison that sweep
exists to produce **does not exist yet**, and no cross-arm np optimum can be quoted from it. Read this
alongside the call-shape rule compiled in
[Benchmark Methodology](benchmark-methodology.md) (*"Tuning constants are CALL-SHAPE specific"* — the
`-fa 1` optimum already inverts between two models on this same GPU). Cross-role parallelism is
stricter still: allow-verdicts are closed-world only for the exact `topology_hash` measured, and any
stack, role, model, CPU-binding or launch-topology change invalidates the matrix before concurrency
may be used again.

### What is still open

The **registry swap** is the one unchecked step: `architect_general` + `coder_escalation`
`model_path` → `Qwen3.8-27B-Q8_0.gguf` (with `draft_model` pointing at the same file), then
`stack_change_pipeline.py` regenerate plus the standard model-stack-change checklist. The optional
vision projector (`mmproj-Qwen3.8-27B-Q8_0.gguf`, 0.63 GB) is not downloaded and the multimodal
question — whether to also stage this arm for `worker_vision`/`vision_escalation` — is explicitly out
of scope for the coder/architect swap.

### Source References (2026-08-16 Qwen3.8 serving arm)

- [`qwen38-27b-replace-qwen36.md`](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — GGUF-header
  verification and the embedded-MTP correction, load smoke (31.98 GB VRAM), the real-prompt
  flat-decode result and its explicit CORRECTION of the synthetic decline, prefill pp512, and the
  remaining registry-swap step.
- [`gpu-candidates-surface-qwen38-update.md`](../handoffs/active/model-evaluation-queue.md#track-gpu-candidates-surface-qwen38-update)
  — the synthetic sweep's per-depth and MTP-workload-gate cells (the retracted values, still present
  in its axis table), the `np=4` @512 batched cell, and the 2026-08-15 24-cell re-run that supersedes
  them.
- [`bulk-inference-campaign.md`](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign) — the concurrent-run
  metric policy (aggregate batch t/s as the Pareto speed objective), the baseline-mutation hard rule,
  the topology-scoped closed-world guarantee, and the E1 `-np 1,2,4,8,16` per-model ladder with its
  interrupted dense-control tail.

## Compiled Update — 2026-08-13: a region-lock grant is not a model-server inference window

**Confidence: verified** — current handoff, redesign protocol, artifact absence, and dispatch-resource
scope were checked together; no inference was authorized or run.

The K-LCM-1 LongCoT-Mini full-run dispatch was not runnable merely because it carried a q2 benchmark
grant. Its v1 protocol floor-saturated (frontdoor `0/402`, worker-general `0/307`), and the v2 redesign
requires RE-4.2 first: a frontdoor-only, 30-row, two-phase non-saturation probe whose admissible band is
overall accuracy strictly between 10% and 90% with approximately complete marker presence. No RE-4.2
artifact exists. The probe itself requires an operator-granted quiet window, current v8/v9 topology
re-attestation, and stopped autopilot; the design note explicitly authorizes no inference. In addition,
the LongCoT runner needs live model-server role ports, which a region-lock-only benchmark grant does not
provide. The durable disposition is therefore `BLOCKED_PRECONDITION`, not a failed or completed run:
execute RE-4.2 in its governed window, and attempt/close K-LCM-1 only if that probe is in band.

### Source References (2026-08-13 K-LCM-1 precondition)

- [Bulk inference campaign](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign) — exact K-LCM-1 dependency,
  prior floor-saturated evidence, resource mismatch, and next action.
- [mainB progress](../progress/2026-08/2026-08-13-mainB.md) — dispatch-premise audit and no-run
  disposition.
- [RE-4 protocol redesign](../handoffs/active/eval-tower-program.md#track-re4-protocol-redesign) — governing probe order,
  acceptance band, quiet-window prerequisites, and inference-authorization boundary.

## Compiled Update — 2026-08-12 (second pass): a gate that fails open by agreeing with itself, and two "missing" things that already existed

**Confidence: verified** — each item was measured through the real consumer rather than inferred from the declaration; the registry-coverage figures are executed-statement counts.

### RETRACTED premise: "25 inference-batch entries are failing closed on a dead topology pin"

The premise inverts under measurement. Of the 25 entries pinned to a dead topology hash and kernel era, only **4 genuinely failed closed**. The other **21 were FALSE-PASSING** — because the topology gate compares the entry's pin against a **stale attestation from 2026-07-20** rather than against the live host. A stale pin and a stale attestation **agreed with each other**, and the gate reported success while both disagreed with reality.

This is the most reusable failure shape on the page: **a check between two artifacts that rot together is not a check.** Re-pinning is necessary and insufficient — 36 entries across 7 files were re-pinned to the live hash and the v9 era, and the residual blocker is a **fresh attestation**, without which the repaired pins would simply agree with a new stale reference later.

The same tree contains the contrast case, which is why the defect was diagnosable at all: two consumers implement the nominally same check, and one is fail-closed on exact match while the other is the attestation-based one above. **Same name, opposite polarity.** When two implementations of one invariant exist, the weaker one is the one that will be in the path that matters.

A sibling premise fell the same day: a host-prep task assumed `numa_balancing=0` did not persist across reboot. It already did, via two independent host mechanisms — the confusion was that the container's `/etc/sysctl.d` is a **different overlayfs layer** from the host's, so the setting was invisible from where it was checked. What genuinely did not persist were `perf_event_paranoid`, the CPU governor and the transparent-hugepage settings, now covered by a boot unit spanning eight settings with 39 fake-root mutation tests plus 7 live assertions.

### Two "missing" capabilities that were already built

- **The role-restart applicator was not missing.** A backlog row framed `restart_role()` as the one absent piece blocking capability promotion; it has existed since late June. What was actually missing was **test coverage of one branch**: the orchestrator-role health-gate path had **zero executed statements across 44 existing tests**. Five induced-failure tests closed it — **49 passing, zero missing statements, 5 of 5 mutations caught**. The applicator has a real production caller chain but stays fail-closed behind a flag with zero promoted registry rows, so nothing changed operationally. Live shadowed restart remains **blocked on a reload window owned by the inference-owning session**, per the reload-ownership rule.
- **A duplicate port registration was not a collision.** Port 8083 appearing twice in the registry had been filed as a blocker; it is **intentional** — one role is an alias of another and they share the server, which is the same-GGUF-roles-share-one-server rule working as designed. Fleet construction resolves cleanly to 6 fleets and 11 bindings with no phantom. The slot count in the original filing was also wrong (2, not 8).

Both are the same lesson from opposite directions: **before building the missing thing, measure whether it is missing.** Two of this week's largest "gaps" cost their sessions a re-derivation and zero implementation.

### A role-attribution correction that changes who owns a banked number

The Probe B result recorded below and on [MoE Optimization](moe-optimization.md) — 12.19 t/s single-instance canonical against 4.3 t/s per instance cross-NUMA, +184% per-request — was **attributed to the wrong role after the 2026-07-31 cutover**. The 122B moved to the critic role at that cutover and the GPU-resident 27B now holds `architect_general`. The numbers are unchanged and correct; **the role label on them was not**. The fix was applied as an append-only correction note rather than by editing the original figures, which is the right handling: a banked measurement's *identity* can be corrected without rewriting the measurement.

The general rule for reading any role-keyed throughput on this page: **a role name is a binding, not a model**, and bindings move at cutovers. Index by model and quant; treat the role as of-its-era.

### Duty cycle: the instrument, not just the number

A compute duty-cycle figure circulated at ~19–20% and is **~8–9% receipted**. Two independent errors produced it: the 19% window was scoped to a couple of hours and quoted as covering a whole night, and a 3h47m stretch with **zero compute receipts** was treated as measured rather than **unwitnessed**. The instrument was also wrong in kind — instantaneous samples used as a utilisation *rate*, where the load average (which peaked at 38.84) is the rate. Any serving-utilisation claim needs its window, its instrument, and an explicit unwitnessed category.

### Source References (2026-08-12, second pass)

- [`reboot-gated-inventory-and-staging.md`](../handoffs/active/numa-placement-and-contention.md#track-reboot-gated-inventory-and-staging) — the 21-of-25 false-passing gate, the two-consumer polarity split, and the host-persistence premise correction.
- [`capability-registry-and-promotion.md`](../handoffs/active/stack-lifecycle-program.md#track-capability-registry-and-promotion) — the applicator premise correction and the zero-coverage branch closed to 49 tests.
- [`autopilot-continuous-optimization.md`](../handoffs/active/autopilot-program.md) — the port-8083 alias resolution and the fleet/binding recount.
- [`gpu-serving-tie-in-program.md`](../handoffs/completed/mi210-serving-program.md) — the Probe B role-attribution correction, applied append-only.
- [`progress/2026-08/2026-08-12.md`](../progress/2026-08/2026-08-12.md) — the duty-cycle scope and instrument corrections.

## Compiled Update — 2026-08-12: fixing only the cited line would have left every streaming client corrupted

**Confidence: verified** — read from committed code and its guard tests, plus direct execution of the validation path against the live template. Items marked committed-not-live are explicitly not in effect until the owning session reloads at its own boundary.

### The fail-open 200 was four sites, not one — and a stream cannot retract its 200

The 2026-08-11 finding (backend failures returned as HTTP 200, so retry logic, error metrics and every eval scorer read an outage as a model answer) cited a single non-streaming line. **The identical fail-open sat at three further streaming sites plus the uninitialised-primitives case** — and streaming is the SDK default for most harnesses, so fixing only the cited line would have ticked the box and left the majority path corrupted.

Two consequences the original finding did not name, both from the same blanket handler:

- It swallowed the **503 raised twelve lines above it** for uninitialised primitives.
- It swallowed the **contention-denied exception**, which has a dedicated `503 + Retry-After + failure_provenance` handler — so documented back-pressure arrived at the caller as prose and nothing retried.

Now typed exceptions propagate and everything else is a **502**. The streaming sites emit a **terminal SSE error event** rather than streaming the error as content and closing with `finish_reason: "stop"`, because **a stream cannot retract its 200** — once the status line is out, the only honest channel left is the event stream itself.

> **When a fail-open is found on one path, the finding is the class, not the line.** Enumerate every path that reaches the same handler before closing the row.

A companion cleanup on the same principle: two dashboard-facing fallbacks silently substituted a *plausible* value on failure — an unfiltered manifest rendering other-mode ports as "expected", and an empty list rendering as a **healthy empty stack** rather than a read failure. The **fail-open was deliberately kept** (for a status panel, over-reporting beats dropping the panel); what was fixed is the **silence** — each now warns, naming what was substituted and why, with a negative-control test asserting the healthy path does *not* warn.

### A dry-run flag that is not wired is worse than no dry-run flag

`orchestrator_stack.py start --validate-only` was **declared and never read**: the argparse entry existed with help text *"Validate stack template and exit"*, and a grep for its destination across the whole file returned only the declaration. `main()` dispatched `start` straight to the launcher with no branch — so **the documented dry run launched the production stack.**

> **A missing implementation made a safety affordance do the opposite of what it advertised, and it manufactures exactly the confidence needed to run the command.** Note the test that would not have caught it: *a test asserting the flag EXISTS passes today.*

Now wired, with two design choices worth keeping: the branch sits **before dispatch**, so no code path between the check and the launcher can start a server; and it exits 0 on valid, **1 on invalid *or unloadable***, so an unloadable template fails closed rather than falling through to a launch. Its guard test drives `main()` through argv with the launcher booby-trapped **plus a control proving the trap can fire** — the positive alone would also pass if `main()` never reached dispatch for an unrelated reason. Executed directly against the live template it returns `validate-only: stack template 'default' — PASS` / `nothing was launched`, exit 0.

**Guard scope must match what the action mutates.** The new validation path initially sat *below* the running-bench guard — which covers start/stop/reload because those **mutate the host**, and exists because a lifecycle action once destroyed 1 h 09 m of decision-gating measurement. Validation mutates nothing, so `--validate-only` returned a refusal whenever a bench was detectable: **pure config validation was unavailable exactly when the host is busy, i.e. when you most want it.** Fail-closed, never dangerous, just useless at the moment of need. Hoisted above the guard, with a test asserting a **real** `start` is still refused under identical conditions — or the hoist could have been implemented by weakening the guard for every start.

### The stack-change gate's catch-22 now names its own escape

The gate refuses a launch while live ≠ config; the only cure for that drift is a restart; the restart requires the launch it just refused. **The obvious operator reaction — retry `start` — cannot work**, and the fatal message said only that it refused. It now names the escape: `stop --all` first, after which there is no live process to drift against. Message-only, no behaviour change, and the escape was **verified to exist before the message was written** — a fix that ships an unverified command is the same defect wearing the new name.

A sibling correctness note on the launcher: **keying on a structural property survives a topology change that breaks name-keyed code.** The NUMA-mode resolver (arg → runtime-facts manifest → shell env, then probe the realized fleet and *override* a disagreeing resolution, logging the correction) still returns the right answer after the lineup changed, because its probe universe is defined as *the non-full instances* rather than by shape name. Verified by classification with no live probing: full ports and non-full ports together classify as `both`, and the empty set classifies as unknown — deliberately fail-safe, so a cold start falls back to manifest/env rather than fabricating a mode. **The label went stale and the behaviour did not.**

### `-c` provisioning re-decided: lazy faulting relocates the cost, it does not remove it

The standing rationing of context length rested on launch-time cost, which was later measured at ~zero. The decision package that followed corrects the inference rather than the measurement: **lazy KV faulting relocates the cost from launch to load.** Resident-set size grows toward the full reservation exactly when requests genuinely use deep context, so max-provisioning converts a **launch-time guarantee** (KV bounded by construction) into a **runtime exposure** — worst case being the sum of full-window KV over all resident roles, hit silently under concurrent deep-context load. *"~Zero" was measured at reservation and short context — true, and not the number the decision needs.*

Options as filed: **(A)** max-provision fleet-wide plus a compaction/eviction policy above the server — full trained window everywhere, but that policy machinery does not exist and the worst-case sum is uncomputed; **(B, recommended)** a **staged raise** — raise context only where the lineup's summed full-window KV fits RAM with stated margin, computed **mechanically at priors/stack compile time so the gate is a check, not a judgement** — and keep rationing elsewhere until (A) exists; **(C)** status quo, the worst option, because it is a rationing decision standing on a premise now measured false. Sequencing note that costs nothing to honour: fold the change into the next recompile so the rebuild is paid once. **Ruling belongs to the lineup owner plus operator; the row stays open.**

### Registry hygiene for status surfaces: a liveness probe is not a freshness probe

Every entry in the dashboard registry declared the **transport** health path, while the server's own source states plainly that it means only *this process is serving*. **A registry entry buys liveness of the SERVER, not freshness of the DATA** — an automated consumer reading that field as "the page is fine" reads a much narrower claim than it thinks, and the probe stays green over a dead producer. One entry has been repointed to its three-valued fold; the pattern generalises to every surface added under the plane rule.

Filed alongside and still **OPEN**: drift in the production-kernel attestation renders loudly as a failure class, but a **missing** attestation renders as a single muted line with no reason and no alarm class — on the one surface whose job is to assert which kernel is production. The neighbouring reader already synthesises an explanatory sentence when the file is merely absent; the summary passes the error straight through.

### Source References (2026-08-12)

- [`progress/2026-08/2026-08-12.md`](../progress/2026-08/2026-08-12.md) — the streaming-site enumeration, the `--validate-only` wiring and guard hoist, and the registry/attestation findings
- [`progress/2026-08/2026-08-11.md`](../progress/2026-08/2026-08-11.md) — the stack-gate catch-22 message fix and the fail-open fallback warnings
- [`handoffs/active/numa-placement-and-contention.md`](../handoffs/active/numa-placement-and-contention.md#track-numa-placement-defect-20260730) §T12 — the `-c` provisioning decision package and its three options
- [`handoffs/active/autopilot-program.md`](../handoffs/active/autopilot-program.md) — the rows these closures were pulled from
- `epyc-orchestrator/scripts/server/orchestrator_stack.py`, `scripts/server/realized_fleet.py` — read directly for the validation branch and the mode classifier

## Compiled Update — 2026-08-11: a fail-open 200 masked backend outages as model answers; a region-lock regression recurs in derived priors

**Confidence: verified** — both findings read directly from committed code and tests. The region-lock fix is **IN-PROGRESS** (owner: `inference`, gated on a stack relaunch) and must not be read as resolved.

### Every eval fan-out through `:8000` had been scoring backend outages as low-quality generations

`/v1/chat/completions` caught *every* exception into a generic `[ERROR] Backend failed: {e}` string and returned it as a normal 200 completion — so retry logic, error metrics, and every eval scorer reading through this route read an infrastructure outage as a model answer. The fix (`a4e398fc`, `f8479a72`) lets `HTTPException` and `ContentionDenied` propagate and maps everything else to 502 (this route is a gateway; the fault is the upstream's). The finding as filed cited one non-streaming call site; the same fail-open pattern was independently found at three further streaming sites plus an uninitialized-primitives case — a stream cannot retract an already-sent 200, so those now emit a terminal SSE `error` event instead of streaming the error as generated content with `finish_reason: "stop"`. Guards assert both directions (three failure-path tests verified to FAIL against pre-fix HEAD in a detached worktree; two success-path tests pass on both sides), closing the false-negative "the guard would pass just as happily if the route errored on everything" shape. 292 tests passed.

### A NUMA-topology region-lock regression recurred, this time in the derived priors rather than the launch config

`derived/stack_priors.yaml` drops the `NUMA_FULL` instance for every quarterable-fleet role (frontdoor `8070`, worker_general `8072`, ingest_long_context `8085`) — the exact triplet the operator ruled "accidental and clearly a mistake" on 2026-07-23, now recurring one layer downstream in the derived priors rather than the launch config that caused the first instance. A HALF instance is advertised as the FULL instance via `ServerURLsConfig().frontdoor`, and this is the confirmed root cause of 7 of 9 red promotion-gate unit tests — the tests assert the topology-declared lineup and are correct; editing them to expect halves-only would encode the regression into the gate itself, the same "guard that asserts the defect" shape already retired elsewhere in this stack. **IN-PROGRESS**: the fix requires a `--numa-mode both` stack relaunch plus a priors recompile (owner: `inference`); a standing, falsifiable prediction is on record that all seven tests go green with zero test edits once that lands.

### Source References (2026-08-11)

- [`progress/2026-08/2026-08-11.md`](../progress/2026-08/2026-08-11.md) — mainB's HS-OD-2 fix narrative and the A4/P0-1 region-lock root-cause derivation
- [`harness-selection-and-integration.md`](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — HS-OD-2 closure
- [`numa-topology-cutover-resume-20260730.md`](../handoffs/active/numa-placement-and-contention.md) — P0-0, the derived-priors `NUMA_FULL` drop
- [`gpu-serving-tie-in-program.md`](../handoffs/completed/mi210-serving-program.md) — P2-5l closure (`NUMA_NODE0`/`NUMA_NODE1` constant deletion, quarter-name attribution repair)
## Compiled Update — 2026-07-29 GPU shadow lane: built, inert, NOT activated

The MI210 acquired a *designed and largely implemented* serving lane during the
2026-07-28/29 window. **Nothing about it is live.** The GPU serves no production
traffic, the master registry is frozen, no registry proposal has been applied, and
the activation choreography (Steps 0-7) has not been run. Read every item below as
"code and data that exist and are tested", never as "a serving capability the stack
has".

Confidence: `verified` for the landed code, test counts, on-disk artifact hashes and
region-lock/sysfs observations — all of which were re-checked rather than restated;
**no throughput or quality claim about the lane exists yet**, because the lane has
never served a request. The Phase-3 bake-off that would produce one has not started.

### Key Findings (2026-07-29)

- **The shadow-only invariant (D3) is the governing constraint, and it is enforced
  structurally rather than by policy memory.** "The GPU lane serves no production
  traffic until Phase-3 bake-off evidence + operator three-gates sign-off." The
  tenancy module has **no apply path at all** — D3 by absence of the function, not a
  flag over one — and `render_registry_proposal` emits diffs only. The np_ceiling
  loader sits behind a default-off `ORCHESTRATOR_FEATURE_GPU_SHADOW_LANE`; the
  preflight probe is plan-only and was never run. 170 lane tests pass across the
  four suites at integrated HEAD.
  [gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md)

- **The inertness guarantee got *weaker* as the lane got more complete, and the
  handoff says so rather than letting it pass.** The original P0-7 witness was
  lexical ("`gpu_shadow_lane` does not appear in `orchestrator_stack.py`"). P2-6
  legitimately added gated lane plumbing, so that assertion could not survive and was
  reworked into a structural witness (no manifest/NUMA/port/server row exists, so no
  gated branch can fire; every compile output byte-identical to the pre-lane state).
  The safety property therefore changed from **two independent barriers (no code AND
  no data) to one (no data)**: a single data edit adding a `PORT_MAP`/`ROLE_LAUNCH_META`
  row now suffices to make live code fire. That is a deliberate tradeoff, named
  explicitly so a later reader does not assume the old, stronger property.
  [gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md)

- **An idle MI210 does not imply a startable lane — measured, not inferred.** The
  lane's host threads pin to SMT siblings 184-191 → physical cores 88-95 → atomic
  region `q3`, so starting it requires holding `q3`'s flock, the same lock production
  CPU roles take. Observed 2026-07-28: `q0`/`q1` held by frontdoor, `q2` free, `q3`
  held by a `bench-e8-quality` run — while `rocm-smi` simultaneously reported VRAM 0%
  and no KFD PIDs. The GPU was entirely idle and the lane was still not startable.
  Activation waits for the `q3` holder to quiesce-and-drain at its own boundary and is
  never forced (fabric axiom 4).
  [gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md)

- **Tenant landing (P2-2) closed on two of three tenants, and P2-2 itself is NOT
  closed.** All three D2 tenants were already on disk, so the pass required zero
  downloads and the `curl -C -` resume-corruption hazard was off the critical path.
  Dense-27B stock is **verified landed** by an independent local re-hash
  (28,665,067,072 B, sha256 `5927dc06…43897b2a`) rather than a restatement of the
  existing attestation. MiniCPM-o's artifacts verified against both runbook P4 hashes
  (plus a newly-recorded audio-F16 hash, out of runbook scope). But the MiniCPM-o
  *promotion* (P2-2c, Steps 1-6) is **not executable**: runbook precondition P7 FAILS
  because no fleet port is listening, and Step 2 forbids a manual mode override in
  exactly that case. That is a genuine constraint, not a preference — the executable
  deliverable was the proposal, and no file in either repo was edited.
  [p2-2-tenant-landing-readiness](../docs/reference/p2-2-tenant-landing-readiness-20260729.md)

- **The third tenant is blocked by a capability gap D2 did not anticipate, and the
  operator deferred rather than fixed it.** Measured on the actual runtime: the
  deployed whisper is faster-whisper large-v3-turbo on **CTranslate2 4.7.2, which has
  no ROCm/HIP backend** (`cuda_devices 0`); `whisper_server.py:61-62` hard-codes
  `device="cpu"`. whisper.cpp is not on this host. Critically, **D2's "~1.6 GB" was
  the CTranslate2 directory's disk footprint — the size of a model that cannot execute
  on the device — never a measured MI210 VRAM figure.** Blast radius is fail-safe: the
  np_ceiling `phase2_resident_set` rows bake that 1.6 GB in, so if whisper never lands
  those budgets are *conservative*, under-stating available VRAM; no ceiling
  over-authorises and no cell needs withdrawing. The operator chose **W3 (defer)**;
  whisper is refiled as P2-9 downstream of the bake-off, with W1 (stays on CPU) the
  standing recommendation and W2 (port to whisper.cpp on HIP) explicitly ruled out for
  now. A comment-only banner was added at the head of
  `gpu_shadow_lane_np_ceiling.yaml` specifically to block the obvious wrong reaction —
  "whisper isn't landing, so free up its 1.6 GiB."
  *Overtaken 2026-09-24:* W2 happened anyway. whisper.cpp on HIP served on the MI210 from
  2026-07-31, and the operator then moved STT and TTS to the CPU on 2026-09-24 (KVU-11). Speech
  placement is now owned by the conversation-stack program: CS-12 puts the cascade on the
  second MI210, and CS-9 measures co-residency. P2-9 carries a cross-reference for its owner to
  close. ([conversation-stack](../handoffs/active/speech-and-multimodal.md),
  [gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md))
  [p2-2-tenant-landing-readiness](../docs/reference/p2-2-tenant-landing-readiness-20260729.md),
  [gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md)

- **"One artifact = one tenant = one policy row; identity is (path, bytes, sha256),
  never a flag on a shared row."** The rule was adopted after a near-miss whose failure
  mode is silent-wrong-answer: FF-MTP is a *separate GGUF* (30,239,022,560 B, 866
  tensors = 851+15) from its non-MTP sibling (29,787,701,792 B, 851 tensors). Modelling
  MTP as a flag on one shared row would have sized the tenant at 27.74 instead of 28.16
  GiB — a wrong number with no error anywhere.
  [gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md)

- **Lane admission priority orders admission, never eviction — and the shed-batch class
  is partially self-defeating.** §3.2 states explicitly that a higher class may be
  admitted ahead of queued work and may stop new lower-priority admissions, but may NOT
  interrupt a request already decoding, at any priority; reclaim stays quiesce-and-drain.
  This is spelled out because "priority queue" ordinarily implies preemption and here it
  must not. Separately, the shed-batch class's premise ("CPU is stressed, move batch work
  to the GPU") is undercut by the lane not being a pure GPU resource: its host threads sit
  on `q3`'s physical cores, so shedding consumes CPU in the region most likely contended
  under CPU stress. Net benefit is `(GPU gained − q3 CPU lost)` and is **never measured**.
  Classes 3-4 flags are reserved but deliberately *not registered* in `src/features.py`,
  on the reasoning that a flag for an unbuilt feature reads as "someone can turn this on".
  [gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md)

- **The slot fabric is being amended by the program, not replaced — and it has a named
  hole.** The tie-in program is the ACTIVE execution vehicle; the heterogeneous-slot-fabric
  handoff remains DESIGN-GATED and is the axiom source the program cites by name (the GPU
  gets its own non-blocking flock rather than a CPU pseudo-region per axiom 1; `force_release()`
  raises by construction per axiom 4). The amendment recorded 2026-07-29: **GPU host threads
  are an implicit consumer the fabric does not model** — no slot, no lease, no epoch, so
  quiesce-drain cannot cover them — and the fabric must not be finalised without closing it.
  The fabric's own contract was separately generalized (2026-07-27) into a resource-admission
  blueprint spanning the orchestrator CPU placement layer and the session bus, with the
  axiom-1 consequence stated sharply: **observing holders is not exclusion (TOCTOU); only
  acquiring is.**
  [heterogeneous-slot-fabric-residency](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency)

- **Activation sequencing is decided (D11, hybrid "sign-off last") but not executed.**
  Order: P2-2 tenant landing → Steps 0-7 choreography → the P3-1/P3-2 bake-off starting on
  the **incumbent 184-191 placement** (with a placement-pending caveat on absolute latency
  and token economics) → the P2-5j placement sweep folding into the P2-5c campaign →
  placement + carve + residency decided *together* at the verdict → **P3-3 production
  sign-off last**. Both irreversible acts (minting a carve, production sign-off) sit after
  the sweep. [gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md),
  [progress 2026-07-29](../progress/2026-07/2026-07-29.md)

### Open Questions (2026-07-29)

- Nothing in Phase 3 has run, so the lane's serving characteristics are entirely unknown:
  the bake-off's own published MDEs (~0.20 SWE / ~0.19 LCB / ~0.13 critic) say the critic
  duty is the discriminating signal and the coder case will likely turn on token economics
  — but that is a design expectation, not a result.
- P2-2c (MiniCPM-o Steps 1-6) needs the fleet up *and* a runbook P1 operator grant; until
  then P2-2 stays open.
- The P2-5 decision rule has an explicit unbuilt dependency chain: E8 signature → AutoPilot
  resume → stress duty cycle becomes measurable → complexity threshold settable → rule
  executable. AutoPilot is currently down. The stress duty cycle is measured nowhere, and
  measuring it under present conditions would wrongly close the shed-batch class on a
  measurement artifact.
- Does whisper belong on the MI210 at all (W1 vs W2)? Deliberately unanswered until the
  bake-off numbers exist.

### Source References (2026-07-29)

- [gpu-serving-tie-in-program.md](../handoffs/completed/mi210-serving-program.md) — ratified
  decisions D1-D11, the shadow-only invariant and its structural enforcement, the P0-7→P2-1c
  witness degradation, the `q3` coupling, tenant/policy identity rule, admission-not-eviction
  contract, and the Phase-3 gates.
- [p2-2-tenant-landing-readiness-20260729.md](../docs/reference/p2-2-tenant-landing-readiness-20260729.md)
  — independent re-hash of all three tenants, runbook P1-P7 verdicts (P7 FAIL, no fleet port
  listening), and the whisper capability blocker with its fail-safe blast-radius analysis.
- [heterogeneous-slot-fabric-residency.md](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency)
  — the target architecture and axiom source; the 2026-07-29 GPU-host-threads gap; the
  resource-admission-blueprint generalization.
- [progress 2026-07-29](../progress/2026-07/2026-07-29.md) — the D11 decision, the W3
  execution and P2-2 rescope, and the pre-reboot state in which none of this is activated.
## Compiled Update — 2026-07-26 E8 rebaseline hold

Production remains frozen on `production-consolidated-v8`; the post-freeze E8
quality boundary is a fail-closed rebaseline, not a stack change. The quality
fence and empty-frontier bootstrap receipts are complete and AutoPilot was
re-armed on the unchanged frozen-v8 both-mode lineup with only
`kv_compaction` suppressed. At this checkpoint the numeric frontier remains
in progress (`7/16`); its exact-stop `16/16/0` boundary precedes the human-only
quality-baseline evidence/apply path and the Laguna Q4 CPU lane. No registry,
lineup, or serving-kernel conclusion is implied.

### Source References (2026-07-26 E8 rebaseline hold)

- [AutoPilot decision-plane audit](../handoffs/active/autopilot-program.md#track-autopilot-decision-plane-audit-2026-07-22) — ratified receipts, re-arm state, and remaining numeric/quality gates.
- [Post-v8 master handoff index](../handoffs/active/master-handoff-index.md) — CPU/GPU campaign ordering and frozen-kernel constraints.
- [Progress 2026-07-26](../progress/2026-07/2026-07-26.md) — checkpoint count and human-only apply boundary.
- [AutoPilot digest 2026-07-26](../progress/2026-07/2026-07-26-autopilot.md) — current numeric-trial activity; it does not override the checkpoint's exact-stop gate.
- [Bulk inference campaign](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign) — related post-v8 campaign context; no additional serving conclusion was promoted from this source.
## Compiled Update — 2026-07-24

The operator ruled the v7-cutover's quarters-only launch an **accidental regression**, not a ratified design, and the CPU lineage restored the big+quarters lineup same-day behind a new additive, no-outage promotion path. In parallel, the WP-12 server-fleet layer (one `ConcurrencyAwareBackend` per physical fleet, replacing N per-role URL/CAB copies) flipped live, and its case-10 acceptance gate surfaced a load-bearing finding about how within-role concurrency actually works in production. Confidence: `verified` for the landed/flipped code and the measured live gates; `observation` for the E5 scout numbers referenced below (pre-cert, direction-only — see [Hardware Optimization](hardware-optimization.md)).

### Key Findings (2026-07-24)

- **The "quarters-only" v7 lineup was a mistake, not the design — restored same day via a new additive promotion primitive.** Operator ruling (verbatim intent): every role runs a full-performance instance *plus* quarter instances for concurrent aggregate boost; exclusivity is a **dispatch-time thread-overlap property** (region locks), not a launch-time mode choice. `orchestrator_stack.py` gained `start --only <role> --numa-mode both` (`_only_mode_transition_allowed`): over an already-quarters-live fleet it launches **only the missing big instance**, skip-healthy, zero outage to running quarters. Executed for all three quarterable fleets — worker_general 8072 (full, interleave), frontdoor 8070 (NODE0 half), ingest_long_context 8085 (NODE0 half) — sequentially, three-gates green (pipeline + 183-test promotion suite + live affinity + solo-dispatch-lands-on-big verified per fleet). J2/J3 KV-migration replay then PASSED on the restored lineup: forward=6, reverse=1, committed=7, aborted=0. [stack-lineup-dossier-2026-07-23](../handoffs/archived/stack-lineup-dossier-2026-07-23.md), [within-role-placement-state-machine](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine)

- **A 5-agent read-only archaeology settled a genuine operator-recall vs. git-history conflict — both sides were partly right.** The operator recalled "2 halves + 4 quarters" per role and a 192-thread architect; git history showed the fulls were deliberately dropped at v7 cutover (mode-exclusivity contract 2026-07-21, `full_disabled`). Resolution: **the launch-time drop was real and deliberate** (accurate history) **but was never operator-ratified intent** — hence "accidental." Separately, **"2 halves per role" was never a committed config** — the one live 2-half event (2026-05-26, certified affinity) was an ad-hoc experiment that measured **negative** (co-run ratios 0.455–0.541: two 48-core halves contend on the memory channels serving the shared mmap'd weight pages) and was reverted same day. The architect has always been -t 96 physical-only, never 192 threads; `worker_vision` ran 4 quarters for ~90 minutes once (2026-05-24) and was deliberately reverted with a regression-test pin (flat scaling, 11.39 vs 11.30 t/s — model too small to benefit). [stack-lineup-dossier-2026-07-23](../handoffs/archived/stack-lineup-dossier-2026-07-23.md)

- **WP-12 fleet layer flipped live; its case-10 acceptance gate found that production within-role concurrency comes from OS process fan-out, not the role-concurrency semaphore.** `ServerFleet`/`RoleBinding` (one CAB per physical fleet, one breaker/lock identity per endpoint, same-fleet fallback compiled to a no-op) merged and flagged live (`ORCHESTRATOR_FLEET_LAYER=1`) after 33/33 acceptance + 53/53 regression. The live case-10 burst probe (worker_math, 4-wide) passed cleanly — 4 disjoint busy quarters, fleet identity on every dispatch, zero same-fleet fallback — but surfaced **C10-F1**: `live_warm_worker_slots()` filters `tier=="warm"`, and every live production role is `hot`, so `get_role_max_concurrency()` resolves to **1 for every role**; the in-process `Semaphore(1)` therefore serializes each role fully **per API worker**. The real within-role concurrency mechanism in production is **6-uvicorn-process spread × cross-process region flocks**, not a role-level concurrency cap of N — a single-worker API test artifact (staircase completion times) had been silently misread as semaphore behavior. A follow-up flag (`ORCHESTRATOR_FLEET_ROLE_CONCURRENCY=1`) derives `get_role_max_concurrency` from the realized fleet's disjoint-quarter capacity instead — built and tested, but **default OFF** (raises real in-process concurrency; deploy decision), timed to enable **after E5** so every E5 comparison and the R3 eval-lane baseline describe one consistent lane. [wp12-fleet-layer-design](../handoffs/active/stack-lifecycle-program.md#track-wp12-fleet-layer-design), [batched-decode-measurement](../handoffs/active/numa-placement-and-contention.md#track-batched-decode-measurement)

- **The inference-batch `/loop`'s runnable island stays empty; ownership of the CPU-gated residuals formally transferred.** All remaining manifest entries are operator/build/model-download gated. A **parked-island decision menu** was written for one-word operator approvals: ROUTE-A1 (shape-keyed step-2 smoke) recommended parked until post-E5 (its design may be reshaped by E5's R4 capability rows); ROUTE-A2 (edit-transaction A/B) recommended folded into the architect-bench Phase-2 SWE-bench corpus effort (same multifile-edit task family, one corpus for two consumers); RE-4 (LongCoT-Mini calibration, floor-saturated 0/402+0/307 under answer-only grammar) recommended a suffix-extraction redesign (free reasoning + a terminal `solution = X` line + a new `structural_exact_match` scorer) over LLM-judge extraction or dropping the entry. Ownership of A2/RP-5 (fenced CPU 122B-Q4 architect arm — see [Quantization](quantization.md)) and RE-4 transferred to the CPU lineage as the operator moved GPU-only. [inference-batch-loop](../handoffs/active/eval-tower-program.md#track-inference-batch-loop)

### Open Questions (2026-07-24)

- `ORCHESTRATOR_FLEET_ROLE_CONCURRENCY` stays off pending the post-E5 window — will enabling it change the R3 eval-lane baseline enough to require a second re-measure, or does one combined re-baseline suffice?
- The dual-half 2026-05-26 negative result is pre-v7-era (kernel + model era both changed since) — does E5's C1b cell (2×half) confirm or overturn the contention physics under the current kernel? (The E5 W0 scout, see [Hardware Optimization](hardware-optimization.md), suggests confirm-but-model-dependent.)
- Registry `server_mode` primaries still point at ports the fleet layer no longer needs verbatim (8070/8072/8085 vs realized quarters-plus-big) — reconciliation deferred to WP-13/14 cleanup.

### Source References (2026-07-24)

- [stack-lineup-dossier-2026-07-23.md](../handoffs/archived/stack-lineup-dossier-2026-07-23.md) — 5-agent archaeology + operator override + same-day restoration; per-role intended/configured/realized table; reader-contradiction resolution.
- [wp12-fleet-layer-design.md](../handoffs/active/stack-lifecycle-program.md#track-wp12-fleet-layer-design) — fleet-layer design, flip-boundary execution, case-10 live gate, C10-F1/F2 findings.
- [within-role-placement-state-machine.md](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine) — DESIGN CONTRACT (full/quarters mutual exclusivity is dispatch-time), WP-12 checkbox closure, J2/J3 restored-lineup pass.
- [inference-batch-loop.md](../handoffs/active/eval-tower-program.md#track-inference-batch-loop) — parked-island decision menu, ownership transfer.
- [progress 2026-07-23](../progress/2026-07/2026-07-23.md) — restoration execution log, WP-12 flip-boundary sequence, case-10 evidence.
## Compiled Update — 2026-07-21

### Addendum (same day, evening): within-role placement fixed end-to-end (DISPATCH-A/A2/A3)

Operator-driven investigation ("four healthy NUMA-pinned quarters should decode concurrently")
uncovered a three-layer serialization stack, fixed in orchestrator `99dd6c92`+`570200ff`+`5408109f`:
(1) the dispatcher emitted the all-region full candidate first while the live 4-quarter stack had a
quarter **impersonating the full slot** — each worker_general decode held all 4 per-role + all 4
GLOBAL cross-role mutexes, blocking **every role machine-wide** ~26s/request (invisible production
head-of-line); (2) the placement filter consumed an attribution holder view that phantom-reported
the full → all disjoint quarters queued; (3) the misaligned full stranded one quarter and shifted
region-locks off their physical cores (cross-role collision hazard). Fixes: policy-aware candidate
construction + alignment guard, exact held-regions filter, and misaligned-full **demotion** to its
true topology index. Result: first-ever 4-wide same-role decode (EV-11c live on all four quarters),
mode-exclusivity design contract recorded (full/half XOR quarters; burst abandons the big
instance). Operational lessons: eval client needs reconnect backoff (a mid-run API reload burned
~680 questions as connect-errors); SIGSTOP-the-runner is the correct mid-run deploy procedure;
`real_mode:true` is required on manual /chat probes (request-level mock default).

**Source References (addendum):** `handoffs/active/numa-placement-and-contention.md`
(contract + WP-8..11), `coordination/inference-batch/op-bundle.md` (DISPATCH-A row),
`progress/2026-07/2026-07-21.md` (DISPATCH arc), orchestrator commits `99dd6c92`/`570200ff`/`5408109f`.

The inference-batch `/loop` — the single-writer execution vehicle over a 52-entry manifest — completed a clean overnight burn-down and a takeover session that **exhausted the live runnable island**, while a companion **loop-robustness audit** corrected the root cause of the EV-4 stall and hardened the loop against a whole class of topology-change regressions. The load-bearing correction: the EV-4 failure was **not** the v7 kernel cutover — it was the **2026-07-17 `vision_escalation` NUMA rebind (5 instances → 1)** shipping without a contention-matrix recert, which had been silently degrading production cross-role concurrency ever since. Confidence: `verified` for the landed loop/runner/preflight fixes (each with coordination-suite tests) and the terminal ledger outcomes; `observation` for the EV-4 baseline still in flight.

### Key Findings (2026-07-21)

- **Overnight burn-down terminalized 5 entries, then the live island went empty.** DONE_PASS: `BULK-K-EMB-1` (Granite-97M-r2 Phase-B embedder bench — Granite Q8_0 recall@10 0.9333 vs BGE-M3 0.9000, e5-base 0.8444), `ROUTE-A3` (single-worker within-role KV-migration probe), `BULK-hermes-smokes` (13/13 including 2/2 parallel subagents on one :8099 slot), plus `BULK-langgraph-tm7-parity` after **four** attempts. DONE_MARGINAL_OBS: `BULK-kbrag-autowiki-k11` (lexical-weight sweep 0.1-0.3 matched ColBERT-only recall@10 0.5048 exactly → keep `lexical_weight=0`). The takeover session then parked the last two "runnable" entries as mislabeled: **ROUTE-A1** build-gated (`_drive_admit_overlap_probes` is a `NotImplementedError` stub) and **ROUTE-A2** data-gated (no `multifile_edit` corpus on disk) — both first-attempt invalid-passes caught by the `b216fe0f` artifact-validation hardening. Every remaining entry is now operator/build/model-download gated. ([inference-batch-loop](../handoffs/active/eval-tower-program.md#track-inference-batch-loop), [progress 2026-07-21](../progress/2026-07/2026-07-21.md))

- **The runner-robustness audit found the EV-4 failure was three stacked defects, root-caused to a NUMA rebind, not the kernel.** `topology_fingerprint` hashes only `(cpu_list, port, threads)`, so a pure kernel swap cannot move it — a *measured-role NUMA change* did (old shape `df373c79…` → live `8c8cfcbb…`). The stale matrix had, since 2026-07-17, been **silently degrading production cross-role concurrency**: `contention_gate` fail-closes background decode to `QUEUE` and foreground to `DEGRADED_ALLOW` whenever `matrix_health() != OK`, visible only in a counter. On top of that the runner silently degraded fanout→concurrency=1, then a killed partial serial run left a dirty stack plus a decision-grade-*looking* empty result. ([eval-tower-loop-robustness-audit-2026-07-20](../handoffs/active/eval-tower-program.md#track-eval-tower-loop-robustness-audit-2026-07-20))

- **The loop is now hardened against the whole topology-change class, not just kernel promotions.** Landed + verified: the live v7 contention matrix was **re-measured** (15 cross-role pairs on `8c8cfcbb…`, never rehashed — a hash-only bump would certify wrong geometry); the `INFRA_BLOCKED` permanent wedge was broken (`pending()` now re-picks `INFRA_BLOCKED`/stale-`RUNNING` under `retry_policy`); the runner got try/finally + SIGINT/SIGTERM rollback (a killed run always rolls back `eval_batch_serving=1` + `:18070` and writes `summary.json{status:interrupted}`); `decision_grade` is gated on `n_questions>=expected` + `n_scored>0`/`reliability>0` (a degenerate/empty eval no longer returns `decision_grade=True, rc=0`); matrix-freshness + topology-cert became a first-class precondition for *every* `*_eval_fanout` entry regardless of reload; `host_health.py --remediate` was pointed at `flush_cache_with_pause` (not bare `drop_caches`, which pins one NUMA node); and CI + stack-start now bind the committed matrix hash to live `NUMA_CONFIG`. The change-hardening rule (§H) is general: recertify topology-dependent artifacts (matrix, placement caps, entry `required_topology_hash` pins) on any measured-NUMA-role change — a kernel promotion is just one caller. ([eval-tower-loop-robustness-audit-2026-07-20](../handoffs/active/eval-tower-program.md#track-eval-tower-loop-robustness-audit-2026-07-20), [inference-batch-loop](../handoffs/active/eval-tower-program.md#track-inference-batch-loop))

- **ROUTE-A3 closed the live within-role KV-migration probe** — ratifying the placement state machine's session-handover path under real traffic. Final single-worker frontdoor probe: forward=6 / reverse=4 live KV-migrations, `n_aborted=0`, `sessions_over_cap=[]`, one cooldown-guard skip; matrix fresh; focused migration suite 74 passed; API restored to `--workers 6`. This is the under-traffic evidence the 2026-07-20 placement-SM update flagged as still-needed (it had only been verified in-process). WP-3/WP-4 flipped; WP-6/WP-7 full ratification stays open. ([inference-batch-loop](../handoffs/active/eval-tower-program.md#track-inference-batch-loop), [within-role-placement-state-machine](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine), [progress 2026-07-21](../progress/2026-07/2026-07-21.md))

- **EV-4 launched two-phase after an honest concurrency refusal.** Post-B7 a READY row was appended; the first execute was refused by the B2/B5 guard because worker_general's true topology cap is 1 (J5-measured min_ratio 1.005) and the entry still carried the pre-truthful `--min-eval-concurrency 3`. It was rewritten as two sequential per-role phases — frontdoor@3 then worker_general `--allow-serial` (intentional, recorded) — and is now RUNNING as the first decision-grade-capable calibration baseline on the E7 instrument. The refusal is the design working: the runner's forced-role concurrency resolver takes the min safe cap across the roles a fanout will actually hit. ([inference-batch-loop](../handoffs/active/eval-tower-program.md#track-inference-batch-loop), [progress 2026-07-21](../progress/2026-07/2026-07-21.md))

### Open Questions (2026-07-21)

- WP-6/WP-7 full ratification of the placement SM still needs sustained under-traffic forward/reverse migration observation beyond the single ROUTE-A3 probe.
- The remaining manifest backlog is entirely operator/build/model-download gated (RCP prologue OP-6a/6b + stack-restart, PaddleOCR-VL download, multifile-edit corpus, ThinkPRM/GLM downloads) — no agent-runnable serving entries remain in the current quiet window.
- Does the §H topology-recert discipline need a standing pre-commit/stack-start check for *placement caps* and *batch-entry pins* too, or only the contention matrix (matrix leg landed; the other two artifacts are checklist-only)?

### Source References (2026-07-21)

- [inference-batch-loop.md](../handoffs/active/eval-tower-program.md#track-inference-batch-loop) — single-writer `/loop`, 52-entry manifest, overnight terminal rows, live-island-exhausted takeover, EV-4 two-phase relaunch, quiet-window discipline.
- [eval-tower-loop-robustness-audit-2026-07-20.md](../handoffs/active/eval-tower-program.md#track-eval-tower-loop-robustness-audit-2026-07-20) — EV-4 three-defect root cause (stale matrix ← vision NUMA rebind), production cross-role concurrency degradation, and the Cluster A-D + §H change-hardening fixes.
- [within-role-placement-state-machine.md](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine) — placement SM whose session-handover KV-migration path ROUTE-A3 ratified under traffic.
- [progress 2026-07-21](../progress/2026-07/2026-07-21.md) — ROUTE-A3 evidence row, the takeover reconciliation, and the EV-4 launch log.
- [batched-decode-measurement.md](../handoffs/active/numa-placement-and-contention.md#track-batched-decode-measurement) — the E1/E2/E5 batched-decode serving-class context the loop's eval-fanout entries exercise.
## Compiled Update — 2026-07-20

The serving layer gained a **live within-role placement state machine**, decision-grade **single-instance batched-decode** economics, and a **heterogeneous CPU×GPU slot-fabric design** that generalizes (not replaces) the placement machinery. The load-bearing constraint across all three: `_migrate_kv` **cannot preempt an in-flight llama-server decode** — every migration/teleport is session-handover / turn-boundary.

### Key Findings (2026-07-20)

- **Within-role full↔quarter placement state machine is LIVE** (WP-0..WP-5 merged behind flags). `max_safe_concurrency` per role from cpuset-disjointness: frontdoor/ingest/vision = 3, worker_general/architect = 1. It queues-instead-of-overlaps, and migrates sessions transactionally on handover (forward WP-3 + reverse WP-4) with anti-thrash (cooldown + recency window + per-session cap). J1 gate (verified): 3-way frontdoor **1.68×**, 4-way **1.91×** aggregate, no overlap collapse. Per-role policy ratified: frontdoor/worker_general/vision = `burst_prefer_quarters` (worker_general -t48 re-bench 0.77–0.95 after a launcher over-threading fix `da1aed6`; vision quarter-pairs super-linear 1.14–1.27×, full+quarter blocks → full-disabled-under-burst). ([within-role-placement-state-machine](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine))
- **Single-instance batched decode (E1/E2, P-BENCH-3, decision-grade CPU window):** the A3B eval primitive **saturates early** — aggregate `-np 2 ≈ -np 8 ≈ -np 16` (~29 t/s) while tail p95 rises sharply after `-np 2`; the dense control scales more strongly through `-np 8`. E2: a single `-np 8` batch server is **4.86× faster by wall-minutes/eval** than the current 3-concurrent EvalTower fan-out → keep-candidate for a dedicated eval-batch serving class (default-off `eval_batch_frontdoor` on :18070 + feature flag landed; activation smoke passed then rolled back cleanly). Caveat: MoE batching is weaker than dense (distinct tokens hit distinct experts → expert-weight traffic grows with batch). E3 8x8 GEMM batch>1 body = NO-GO (decode BW-killed). ([batched-decode-measurement](../handoffs/active/numa-placement-and-contention.md#track-batched-decode-measurement))
- **E5 NUMA×batch is the never-measured 2D cross** (specced, post-promotion, runs LAST in `inference-batch-loop → architect-bench → E5`): directly tests whether one big high-`-np` server beats quarter-batched servers, and whether workload-class lanes (low-K latency vs high-K throughput) are real. It sets the slot-fabric grid shape. ([batched-decode-measurement](../handoffs/active/numa-placement-and-contention.md#track-batched-decode-measurement))
- **Heterogeneous CPU×GPU slot fabric is a DESIGN, not greenfield** (gated post-v7-promotion + post-E5 + operator). It models the whole machine as one slot fabric — CPU = `N×K` (NUMA instances × `-np`), GPU = `1×K_gpu` — so teleport, residency-swap, and spillover are all slot operations. It **reuses** the live `ConcurrencyAwareBackend`/`ContentionGate`/`NUMA_CONFIG`/KV-migration/anti-thrash machinery and its **no-mid-decode-preemption / session-handover** constraint; new work is only the GPU-as-placement-target, a Layer-2 residency actuator (the ONLY VRAM-touching op, allowlist + hysteresis + kill-switch), and an N-dwell swap hysteresis `N ≥ C·(1−X)/X` (~6.3 min at C=20s/X=5%). Governing principle: **the GPU accelerates; the CPU guarantees** (every GPU model has a designated CPU fallback). ([heterogeneous-slot-fabric-residency](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency))
- **Inference-batch loop** is the single-writer `/loop` execution vehicle over a 52-entry manifest; the current lead island is eval-tower EV-4, while OP-2/GLM-reviewer entries were superseded by the 2026-07-19 readiness work. Quiet-window-gated; never competes with the parallel inference session. ([inference-batch-loop](../handoffs/active/eval-tower-program.md#track-inference-batch-loop))

### Open Questions (2026-07-20)

- Live under-traffic forward/reverse migration observation still needs a single-worker API (`--workers 6` confounds per-worker session affinity; the state machine is verified in-process).
- Slot-fabric provisioning `(N,K)` per model, the CPU "N quarters vs 1 full pool" question, and whether workload-class lanes exist all wait on E5.

### Source References (2026-07-20)

- [within-role-placement-state-machine.md](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine) — live placement SM, per-role policy ratification, no-mid-decode-preemption constraint.
- [batched-decode-measurement.md](../handoffs/active/numa-placement-and-contention.md#track-batched-decode-measurement) — E1/E2 batched-decode economics, eval-batch serving class, E5 spec.
- [heterogeneous-slot-fabric-residency.md](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency) — CPU×GPU slot-fabric design extending the live fabric.
- [inference-batch-loop.md](../handoffs/active/eval-tower-program.md#track-inference-batch-loop) — single-writer campaign loop + quiet-window discipline.
- [gpu-acceleration-path.md](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path) — MI210 fleet-placement sequencing (residency → eval-engine → embedder → prefill offload → drafter farm).
## Summary

The production inference serving stack runs 9+ llama-server instances plus 2-4 auxiliary services, organized into HOT/WARM/COLD memory tiers on a single AMD EPYC 9655 machine with 1.13 TB RAM. The architecture follows a hierarchical local-agent workflow: one model thinks (architect), many models work (workers), and tools decide who is right. This is speculative decoding applied at the system level -- a strong model sets the trajectory, cheap models propose artifacts in parallel, and correctness is enforced by gates rather than agreement.

The server topology maps models to agent tiers. Tier A (frontdoor, Qwen3.6-35B-A3B) handles interactive chat, intent classification, and task routing through the shared frontdoor/coder server. Tier B specialists handle code escalation through `coder_escalation`, long-context synthesis through `ingest_long_context`, and terminal architecture through `architect_general`; the former distinct `architect_coding` live role is retired and now normalizes to `architect_general` only for compatibility. Tier C workers provide parallel burst capacity with auto-scaling. The entire stack is managed by orchestrator_stack.py, which handles sequential startup, health monitoring, NUMA-pinned launching, and granular component reload.

The orchestrator uses a hierarchical configuration system with 15 independent feature flags backed by pydantic-settings. Production mode enables all flags; test mode defaults to all-off for isolation. Critical environment variables redirect all caches, temp files, and data to the RAID array -- the 120 GB OS drive must never receive large writes. Request routing uses round-robin distribution for multi-instance models (frontdoor 4x, coder 4x), with escalation driven by gate failures (lint, typecheck, unit tests), repetition detection, context overflow, or explicit TaskIR directives.

Recent architectural improvements include REAP MoE expert-pruning evidence for the now-retired coding-architect path, attention-matching KV compaction (L1-L4 merged to production-consolidated-v3), and concurrent inference sweeps that determined optimal -np settings per role (frontdoor gets np=2, dense models stay at np=1 due to p95 latency degradation).
## Key Findings

### New Findings (2026-07-16) — refreshed v7 readiness checkpoint and server-launch guard

- **Refreshed experimental v7 `53f6e30a1` is the current serving-side checkpoint, and its N5 semantic dry preflight blocks only on a live `llama-server` process.** The current artifact is `/mnt/raid0/llm/epyc-inference-research/data/specdec_frontdoor_alpha/n5_retest_v7_semantic_preflight_20260716T181836Z/preflight.json`; it no longer reflects the earlier `8e5c555ab` / `180801Z` precommit snapshot. Sources: [GPU-Drafter on MI200 investigation](../handoffs/archived/gpu-drafter-mi200-investigation.md), [Progress 2026-07-16](../progress/2026-07/2026-07-16.md).

- **Launcher hygiene for stack-launched CPU roles now explicitly hides ROCm devices when the launcher is HIP-capable.** The orchestrator guard appends `--device none` for normal launches and `--device-draft none` for speculative launches so fresh server state does not inherit accidental GPU visibility. Source: [Gemma challenge kernel techniques v7](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7).
- **The serving-side N5 readiness checkpoint was superseded by the final execute artifact once the patched v7 candidate landed.** The earlier `53f6e30a1` semantic preflight only proved the stack was blocked on a live `llama-server`; after `da1bf5e2f` fixed `draft-tree` output capacity, the rebuilt `llama-server --version` reports `10077 (da1bf5e2f)` and the execute summary at `/mnt/raid0/llm/epyc-inference-research/data/specdec_frontdoor_alpha/n5_retest_v7_execute_20260716T190836Z/summary.json` is `decision_grade=true`. Sources: [gpu-drafter-mi200-investigation.md](../handoffs/archived/gpu-drafter-mi200-investigation.md), [Progress 2026-07-16](../progress/2026-07/2026-07-16.md).
- **Qwable's first bounded task-quality slice is now closed on both MI210 and CPU, and it does not separate IQ4_XS from Q8_0 on this tiny deterministic set.** The server/chat runner compared the two quants on six tasks and both arms passed `6/6` on MI210; the measured decode rates were `112.15 t/s` for IQ4_XS and `113.62 t/s` for Q8_0. The CPU repeat also passed `6/6` for both, with IQ4_XS decoding faster than Q8_0. This is bounded task-quality evidence only, not a production role-quality claim; the next gate is routing codification plus a broader representative quality suite. Sources: [model-admission-2026-07-16.md](../repos/epyc-inference-research/docs/reference/models/model-admission-2026-07-16.md), [model-smoke-queue-2026-07-16.md](../repos/epyc-inference-research/docs/reference/models/model-smoke-queue-2026-07-16.md), [Progress 2026-07-17](../progress/2026-07/2026-07-17.md).
- **K35.3a registry drift is now closed in the live serving registry path.** Research `ingest_long_context` now uses default-expert Qwen3-Next with `acceleration.type: none`, the stale server-mode model string was corrected, and the orchestrator lean registry/model descriptors/stack priors/current-stack summary were regenerated from the master registry. Validation evidence: the research registry validator reports `0 error(s)` with only pre-existing off-disk catalogue warnings, `stack_change_pipeline.py check --allow-known-gaps --allow-production-blocker-waivers` passes, the focused no-inference promotion suite passes (`181 passed`), and the serving path no longer carries `qwen3next.expert_used_count`. Sources: [Gemma challenge kernel techniques v7](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7), [Progress 2026-07-17](../progress/2026-07/2026-07-17.md)

### New (2026-07-07 — E1 dense-control sweep completed; eval-batch serving activation window smoked and rolled back cleanly)

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review. Sweep numbers below are observations without decision-gating protocol citations.

- **E1 dense-control sweep now has useful-but-not-pristine evidence for the 27B dense model.** The `qwen36_27b_q8` P-BENCH-3 `-np 1,2,4,8,16` sweep with `GGML_IQK=1` completed all `43/43` cells with `0` errors. Tasks/hour scaled `20.11 → 124.62` (≈6.2×), aggregate predicted t/s `1.07 → 6.81`, and p95 latency rose `240.9s → 674.0s`. Because the MI210 server remained live, the run used `--skip-clean-check --allow-host-health-warning` and is classified as useful evidence, not pristine decision-grade. The earlier attempt without `GGML_IQK=1` was aborted and recorded as `ABORTED_UNACCELERATED_ENV.json`. Sources: [batched-decode-measurement.md](../handoffs/active/numa-placement-and-contention.md#track-batched-decode-measurement), [progress 2026-07-07](../progress/2026-07/2026-07-07.md).

- **Eval-batch serving activation window smoked through and rolled back cleanly — mechanism is working, awaiting quality/eval telemetry.** The 2026-07-05 activation window of `eval_batch_frontdoor` (port `18070`) completed as `status=smoke_passed_rolled_back`: API workers attested `eval_batch_serving=true`, smoke answer was `ok`, tap hit expected port `18070`, and rollback disabled the feature + stopped the frontdoor. Activation evidence is decision-grade; representative quality/eval telemetry remains the next gate before any default EvalTower path change. The eval-tower window runner (`eval_batch_serving_evaltower_window.py`) is plan-only by default and requires `--apply --confirm-clean-window` for live evaluation. Sources: [batched-decode-measurement.md](../handoffs/active/numa-placement-and-contention.md#track-batched-decode-measurement).

### New (2026-07-04, DS-7 profile decision + dashboard transport hardening)

- **Userspace OOM protection must distinguish control plane from killable workload processes (2026-06-05).** The host earlyoom deployment protects long-lived orchestrator and AutoPilot processes by setting `oom_score_adj=-1000` after stack start, while leaving transient planner/eval subprocesses killable. Because uvicorn and AutoPilot appear as `comm=python`, process-name ignore rules are insufficient; the durable protection belongs in launcher code (`stack_processes.set_oom_score_adj` and the AutoPilot start path) plus a host-level earlyoom rule that ignores llama-server/sd-server and prefers disposable benchmark processes. Sources: [progress 2026-06-04](../progress/2026-06/2026-06-04.md), [earlyoom-oom-protection.md](../handoffs/completed/earlyoom-oom-protection.md).
- **Three RAM-reclaim mechanisms are distinct and must not be conflated; the stack deliberately pre-warms rather than lazy-loads (2026-06-21).** The serving stack proactively pre-warms ~22 instances at ~653 GB resident with `mlock`, accepting the memory cost to eliminate cold-start latency for a single-user interactive workload. That makes wholesale on-demand lazy-loading (the drove model) an anti-pattern here, not an improvement. RAM is reclaimed by three orthogonal levers that operate at different scopes: (1) **earlyoom** is the reactive last-resort ceiling that kills disposable processes under pressure; (2) **DS-6 quarter-eviction** reassigns quarter cpusets on an idle timeout but does NOT free model weights (the process and its `mlock`'d pages stay resident); (3) the proposed **DS-7 idle-teardown profile** is the only mechanism that frees whole-process RAM, by tearing down COLD/RARE roles (e.g. `sd_server`, `document_formalizer`) after idle, and is explicitly never applied to hot pre-warmed roles. DS-7 idle-teardown is an optional, evidence-gated profile, not a default. Sources: [dynamic-stack-concurrency.md § Research Intake 2026-06-20](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency), [intake-701 (drove)](https://github.com/cleanunicorn/drove).
- **A GPU serving tier is now live: the MI210 (gfx90a) is installed and the fork's HIP build leg is verified, opening a latency tier above the CPU stack (2026-07-02).** The MI210 (CDNA2, 64 GB HBM2e, ROCm 6.2 bind-mount) passed into the devcontainer and llama.cpp's HIP build works on gfx90a from an isolated `production-consolidated-v6` worktree (`-DGGML_HIP=ON -DAMDGPU_TARGETS=gfx90a`); one fp8-guard fix was required because ROCm 6.2 ships only `_fnuz` fp8 types (OCP landed in 6.3). The design intent is explicitly additive — the GPU lifts the hot frontdoor + drafter path into the 100+ t/s regime while architect and workers stay CPU-resident at their already-competitive 20-50 t/s baseline; the MI210 does not replace the NUMA CPU serving tiers. All first-pass GPU numbers are OBSERVATIONS (contended host), not decision-gating per MEASUREMENT.md. Sources: [gpu-drafter-mi200-investigation.md § 2026-07-02 Advancement](../handoffs/archived/gpu-drafter-mi200-investigation.md), [gpu-acceleration-path.md](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path).
- **The GPU story mirrors the CPU one-kernel discipline: llama.cpp-HIP is the production GPU binary; vLLM is a measurement instrument, not a second deployment engine (2026-07-02).** Just as the 2026-06-26 v6 cutover consolidated CPU inference onto one kernel, the GPU path is a single production binary (llama.cpp-HIP, native ggml-cuda + rocWMMA + MFMA, loads GGUF). vLLM is stood up only to answer one question — do its gfx90a kernels beat llama.cpp's roofline ceiling — because vLLM (0.10.1 and even current v0.22.0) does not support the 2026 `gemma4`/`qwen35` architectures and can never be the frontdoor/worker engine for current models. Matched-precision Qwen3-8B fp16 head-to-head: per-stream decode llama.cpp-HIP 62.45 t/s vs vLLM ~69 t/s (+11%); batched 32-way llama.cpp-HIP 909.8 gen tok/s vs vLLM 1129 out tok/s (+24%); both scale ~15-16x from single stream. vLLM's decisive edge is batched serving, not per-stream. Sources: [2026-07-02 ROCm MI210 vLLM deep-dive](../research/deep-dives/2026-07-02-rocm-mi210-vllm-gfx90a.md), [gpu-drafter-mi200-investigation.md § vLLM comparison](../handoffs/archived/gpu-drafter-mi200-investigation.md).
- **GPU-side MTP speculative decoding is demonstrated end-to-end and qwen35 decodes clean on the HIP path, localizing the CPU spec-dec failures to the CPU codepath (2026-07-02).** gemma-4-31B-it-Q4_K_M plus its 514 MB NEXTN head both offloaded to ROCm0 via llama-server (`--spec-type draft-mtp -ngl 99 --spec-draft-ngl 99`) decoded at 43.25 t/s = 1.44x over plain (30.01 t/s) at 59.7% draft acceptance (mean accept length 2.79 of n_max=3) — direct Stage-4/head-on-GPU evidence. Separately, Qwen3.6-27B (arch `qwen35`, gated-delta-net + full attention) decoded clean at 28.69 t/s with `-ngl 99` and no M-RoPE/GDN failures, in sharp contrast to the CPU external-draft/tree-spec qwen35 crashes: the v6 fork's GPU delta-net kernels prove the qwen35 forward pass is fine and the failures live in the CPU speculative codepath. This does not by itself supply the frontdoor drafter α number (N5 gate). Sources: [gpu-drafter-mi200-investigation.md § 2026-07-02 Advancement](../handoffs/archived/gpu-drafter-mi200-investigation.md).
- **On gfx90a, the enabling kernel stack covers the card but the accelerator libraries do not — a gfx90a vLLM is a reference-kernel build, and Vulkan is impossible (2026-07-02).** Triton (`pytorch-triton-rocm`, first-class gfx90a), FlashAttention-2 (CK default + Triton opt-in, ROCm 6.0+), and vLLM's `PYTORCH_ROCM_ARCH` all include gfx90a; but AITER, MORI, and DeepEP are `gfx942;gfx950` only, so an MI210 vLLM falls back to reference Triton/CK kernels rather than AITER's hand-tuned CDNA3 paths — which is exactly the fair comparison against llama.cpp's own reference-maturity gfx90a kernels. Vulkan is definitively impossible on CDNA2 (RADV enumerates zero devices; no ICD targets the compute-only Instinct family), complementing the earlier GT 1030 falsification: HIP/ROCm is the only GPU path. Sources: [2026-07-02 ROCm MI210 vLLM deep-dive § gfx90a support matrix](../research/deep-dives/2026-07-02-rocm-mi210-vllm-gfx90a.md), [gpu-drafter-mi200-investigation.md](../handoffs/archived/gpu-drafter-mi200-investigation.md).
- **MoE-Spec (budgeted-expert verification) is a proven CPU serving mechanism with no live consumer, because the frontdoor runs zero spec-dec today (2026-06-12 portfolio pass).** The training-free technique aggregates routing scores across a spec-dec verification batch, top-B selects experts, and masks the rest before `argsort_top_k` — measured +15.2% forward-pass / +3% end-to-end on REAP-246B at B=40 (robust across builds) and +7.3% on Coder-30B at B=64 (not robust across builds/cache states). But the REAP role was removed from the production stack, the Coder result did not survive PGO, and the frontdoor launches with no `-md`/`--spec-type` flag at all — so there is nowhere to deploy `moe_spec_budget`. Reopen is chained to first enabling frontdoor spec-dec and measuring α on its actual verification batches; do not schedule registry integration on the released gate alone. Sources: [moe-spec-cpu-spec-dec-integration.md § Current State](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration), [gpu-drafter-mi200-investigation.md § Gating Measurement](../handoffs/archived/gpu-drafter-mi200-investigation.md).
- **The OpenAI `/v1/audio/transcriptions` ASR facade is a shipped first-class managed service (2026-06-21).** `whisper_server.py` exposes an OpenAI-compatible transcription endpoint and `start_whisper` is a managed member of `orchestrator_stack`, alongside the existing detached `whisper` launch path. This means the drove-style "OpenAI-compatible proxy fronting a local ASR worker" pattern is already realized in production rather than a gap to close; only drove's process-lifecycle idea (the DS-7 idle-teardown profile above) survives as a candidate. Sources: [dynamic-stack-concurrency.md § Research Intake 2026-06-20](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency), [intake-701 (drove)](https://github.com/cleanunicorn/drove).
- **The DS-7 profile decision retains static pre-warm and parks DS-6 QuarterScheduler (2026-07-04).** `scripts/server/dynamic_stack_evidence_packet.py` now reports `ready_for_profile_decision=true` in `ds_e1_evidence_packet_20260704T192333Z.{json,md}`: stack roster, DS-5 manifest freshness, RI-10 canary evidence, contention matrix, and direct production KV-size measurements all pass. The DS-7 decision artifact `ds7_profile_decision_20260704T194020Z.{json,md}` records `stack_templates/default.yaml` as `steady_state_static_prewarm`, validates it with `python3 scripts/server/orchestrator_stack.py start --stack-profile default --validate-only` (`17` roles, `28` instances, `657` GB), and parks DS-6 until future evidence shows static pre-warm leaves material throughput or latency on the table. The drove findings carry no benchmarks — they are observations from a tiny single-maintainer project, not decision-gating numbers. Sources: [dynamic-stack-concurrency.md § Start Here / Outstanding Tasks](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency), [intake-701 (drove)](https://github.com/cleanunicorn/drove).
- **Stack lifecycle helpers should be direct imports once circularity is removed.** The `stack_commands.py` cleanup moved away from lazy wrapper duplication for checkpoint and MemRL/tool initialization paths, keeping `orchestrator_stack.py` as the CLI shell while reusable process/checkpoint helpers live in focused modules. This preserves the operator-facing command surface while reducing import-shape drift for registry/compiler fallback tests. Sources: [progress 2026-06-04](../progress/2026-06/2026-06-04.md), [routing-and-optimization-index.md](../handoffs/active/routing-and-optimization-index.md).

- **Dashboard activity counts must use exact holder-instance accounting, not region-overlap attribution (2026-05-31).** The scheduler-facing `active_region_holders()` projection intentionally marks every configured instance whose region set overlaps a held lock; that is useful for admission/placement overlap checks, but it over-reports display activity. On a single-slot MTP worker holding all four quarter locks, the attribution view can surface `worker_general: [0,1,2,3,4]`, making the topology/contention panel show "×5 active" for one request. The dashboard-facing contention metrics now use `active_region_holder_instances()`, which groups held region locks by `(role, PID)` and resolves the exact region set to one configured topology instance, so the same worker reports `worker_general: [0]` while admission behavior remains unchanged. [progress 2026-05-31](../progress/2026-05/2026-05-31.md)
- **Cross-role contention must be keyed to physical CPU regions, not just role pairs (2026-05-31).** A live dashboard/tap discrepancy showed `frontdoor.half0` streaming on q0/q1 while `worker_general.full` held q0-q3: same-role/full waits were serialized, but cross-role admission remained placement-blind and allowed a physically overlapping decode. The rollout now has two default-off/staged layers: Step 1 stages `ORCHESTRATOR_CROSS_ROLE_DISJOINT_PLACEMENT=1` in `orchestrator_stack.py` so the next reload arms a role-agnostic `cpu_region.GLOBAL.{qN}.lock`; Step 2 wires dispatch to evaluate the shape-aware gate against each real `candidate_topology_idx` when `ORCHESTRATOR_SHAPE_AWARE_CONTENTION=1` is explicitly enabled. No live reload was performed during the active autopilot run, so production traffic was unchanged. [shape-keyed contention handoff](../handoffs/active/numa-placement-and-contention.md#track-shape-keyed-contention-gating), [progress 2026-05-31](../progress/2026-05/2026-05-31.md)
- **Live-panel staleness is a delivery-path property; a health check that only stats producer files is structurally blind to it (2026-07-05).** The recurring "tap/locks/topology stale AGAIN" reports all had healthy producers and a green `/dashboard/api/health` — the failures lived in one shared serve path (an unbounded 29-port `/slots` fan-out + per-tick region-locks/ps recomputation coupling exactly those three panels) and in client transport wedges (a poll with no fetch timeout behind a jam-forever in-flight flag; a monotonic frame watermark with a client-clock fallback and no reset; SSE-only tap content), all repeatedly re-rolled by AutoPilot restarting the API at every trial boundary. The durable design rule adopted: every failure must be self-healing or loudly visible — bounded fan-out deadlines with degradation counted in the payload (`slots_poll_meta`), TTL caches that fail open to last-good marked `stale_cache`, a 15s client watchdog that rebuilds the stream and fires a poll, per-worker serve-path vitals + an on-demand `?probe=snapshot` real-build check in health, self-clearing in-panel error chips, and a SIGKILL-mid-SSE chaos test as the regression guard. Sources: [progress 2026-07-05 dashboard transport hardening](../progress/2026-07/2026-07-05-dashboard-transport-hardening.md), [loops-and-dashboards audit § P1 dashboard sweep](../handoffs/active/autopilot-program.md#track-loops-and-dashboards-audit-2026-07-05), `epyc-orchestrator/src/api/routes/dashboard.py`, `epyc-orchestrator/tests/integration/test_dashboard_restart_recovery.py`.
- **Freshness verdicts must compare like-for-like scopes: a full-topology hash checked against a measured-subset artifact produces false STALE (2026-07-05).** The contention gate reported `matrix_status: stale` and the operator queued a quiet-window re-bench — but the measured-role hash (`df373c79cc4af06f`) still matched; the live check hashed the full `NUMA_CONFIG` including the auxiliary `eval_batch_frontdoor` role the matrix intentionally excludes. The fix (codex session, orch `3d1706c6`+`120498c9`) centralizes a measured-role-subset topology helper in `src/scheduling/contention.py` and aligns the gate, validator, SafetyGate/EvalTower consumers, and the re-bench tool's validate path to it — saving a quiet window that would only have restated existing evidence. Pattern: before spending measurement time on a "stale instrument" verdict, verify the staleness detector compares the same scope the instrument actually measured. Sources: [contention-matrix-v6-quarter-refresh.md](../handoffs/completed/contention-matrix-v6-quarter-refresh.md), [progress 2026-07-05 dashboard transport hardening § second wave](../progress/2026-07/2026-07-05-dashboard-transport-hardening.md), `epyc-orchestrator/src/scheduling/contention.py`.
- **Completed-task output recovery must not depend on a fixed tail of the structured inference tap (2026-05-31).** Under eval load, `inference_tap_events.jsonl` reached 2.3 GB, so a 1 MB tail covered only seconds of history and older completed tasks rendered as "no output collected" even though their answers were fully present. The dashboard now reverse-scans the tap in bounded chunks for the task's own lines, exits once it has passed the task block, and falls through to rotated siblings. The structured tap now size-rotates under the existing flock, defaulting to a 512 MB cap and three retained files. [progress 2026-05-31](../progress/2026-05/2026-05-31.md)
- **Frontdoor streaming requests must preserve registry chat-template options (2026-05-28).** The frontdoor/coder_escalation shared `8070` instance was healthy under direct probes only when `chat_template_kwargs.enable_thinking=false` was present. The streaming `/v1/chat/completions` adapter had not forwarded the registry `chat_template_kwargs`, unlike the non-streaming path, so Qwen thinking mode could consume the request budget, produce empty streams/timeouts, trigger slot erases, and trip circuit breakers. Fixing the streaming adapter dropped the same bounded `/chat` smoke from about 85.5s to about 10.8s, with llama-server reporting 22.78 t/s raw decode. [progress 2026-05-28](../progress/2026-05/2026-05-28.md)
- **Stack-managed long-lived children must be detached and preserved durably (2026-05-28).** `orchestrator_stack.py` now launches llama-server branches and document_formalizer with detached stdio/session handles, matching the already-hardened uvicorn/sd/whisper paths. Healthy pre-existing listeners are recorded as `ProcessInfo` instead of transient dicts that state persistence drops, stale-port cleanup uses listener-only PID discovery, and state-empty scans now include warm, NUMA replica, Docker, and native auxiliary ports. This prevents "started OK, died when launcher exited" and "healthy service invisible to later stop/status" failure modes. [progress 2026-05-28](../progress/2026-05/2026-05-28.md)
- **Server-URL defaults now follow live worker truth.** `src/config/models.py` no longer carries a separate hardcoded worker URL fallback; the config helper now resolves the canonical worker-general path before falling back, so the compatibility default stays tied to the live worker server rather than a duplicated literal. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/config/models.py`, `tests/unit/test_config_consolidation.py`.
- **Dashboard service hints now read `worker_fast` from the live manifest.** `src/api/routes/dashboard_topology.py` stopped hardcoding the `8102` service hint and now derives the `worker_fast` port from `scripts.server.stack_manifest.PORT_MAP` when present. That keeps dashboard fallback labels aligned with current service truth instead of a stale literal and removes the standalone service-port fallback from the helper. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/api/routes/dashboard_topology.py`, `tests/unit/test_dashboard_helpers.py`.
- **Hierarchical routing dramatically reduces average latency**: Most tokens are generated by simple expansion (frontdoor/workers at 19-50 t/s), not complex reasoning (architects at 4-7 t/s). Only gate failures or explicitly hard tasks escalate to expensive models. [02-orchestration-architecture.md]
- **Sequential model loading is mandatory**: Concurrent mlock crashes the system. Servers start with 5-second cooldown between large models. Vision servers need 90-120s timeout for mmproj + main model loading. [04-production-server-stack.md]
- **Concurrent inference sweep results**: Frontdoor (30B MoE) benefits from np=2 (+121% aggregate TPS, p95 multiplier 1.33). Dense 32B coder rejected at np=2 (p95 multiplier 1.98). Worker 7B rejected at np=2 (p95 multiplier >= 1.505). [04-production-server-stack.md]
- **ORCHESTRATOR_CASCADING_TOOL_POLICY must be set**: Without this env var, the legacy tool permission path denies ALL roles ALL tools because no role has tool_permissions defined in model_registry.yaml. This caused seeding stalls before being fixed on 2026-03-03. [01-runtime-environment.md]
- **REAP MoE expert-pruning evidence is historical, not current serving truth**: A 246B REAP-pruned model replaced the full 480B coding-architect experiment, but the distinct live `architect_coding` role was later retired. Current serving/routing docs should treat REAP rows as historical evidence unless projected into generated descriptors/stack priors. [completed/reap-moe-expert-pruning.md]
- **KV compaction active**: Attention-matching L1-L4 merged to production, enabling passive KV cache compression without orchestrator changes. AM compact is passive-by-default. [active/attention-matching-kv-compaction.md]
- **Qwen3.5 serving requires special care**: lookup causes segfault on hybrid SSM models after 1-3 prompts. No speculation of any kind should be used on hybrid models -- all draft configs are net-negative. moe6-only is stable. [numa-orchestrator-deployment.md]
- **Worker pool architecture evolved significantly**: The 7B f16 worker was replaced by Qwen3-Coder-30B-A3B Q4KM after benchmarks proved it was both 2x faster (39.1 vs 19.2 t/s) and higher quality at similar RAM. [progress/2026-03-21]
- **Round-robin routing implemented**: RoundRobinBackend wraps multi-instance backends using comma-separated URLs. Frontdoor (4 instances) and coder_escalation (4 instances) distribute requests round-robin. Least-loaded routing is a future optimization. [numa-orchestrator-deployment.md]
- **Infrastructure failures produce no reward**: Timeouts, connection errors, and backend-down events are classified separately and excluded from Q-value updates. This prevents slow or flaky backends from biasing routing probabilities. [08-cost-aware-rewards.md]
- **Auxiliary services**: NextPLAID (multi-vector code/doc retrieval, ONNX INT8), LightOnOCR (PDF OCR, 19x PDF speedup), BGE embedder pool (6 instances, probe-first). [04-production-server-stack.md]
- **Qwen3.6-35B-A3B is now the completed production frontdoor upgrade path.** Byte-for-byte identical architecture to Qwen3.5-35B-A3B (same `qwen3_5_moe` model type, same 10x(3xGDN->MoE -> 1xAttn->MoE) pattern). All improvements are post-training only -- no llama.cpp patches needed beyond existing Qwen3.5 support. Performance: 25.6 tps baseline, 27.4 with ngram dm=64 (+10.1%), 57.4 quad-instance, 76.8 eight-instance. Q8 is faster than Q4 (25.6 vs 24.4). Key benchmarks: SWE-bench +3.4pp (73.4), Terminal-Bench +11pp (51.5), NL2Repo +8.9pp (29.4). `preserve_thinking` feature works via `--jinja` flag. The handoff has since been archived after rollout completion. [qwen36-production-upgrade.md](../handoffs/completed/qwen36-production-upgrade.md)
- **llama.cpp v3 production swap delivered large per-role gains (2026-04-10, Package F).** The v3 binary (upstream-merged PRs including #21038 Hadamard auto-rotation and paged-attention registry-driven config) replaced production v2 after a 5-task smoke test. Per-role throughput vs v2 baseline:

| Role | Model | v2 t/s | v3 t/s | Δ | Notes |
|------|-------|--------|--------|---|-------|
| worker_general | Qwen3-Coder-30B-A3B Q4KM | 39.0 | 38.6 | −1% | Noise-level regression |
| frontdoor | Qwen3.5-35B-A3B Q4KM moe6 | 12.7 | 14.3 | **+13%** | Single-instance baseline; 4× NUMA aggregate scales accordingly |
| coder | Qwen2.5-Coder-32B + 0.75B draft | 10.8 | 21.7 | **+101%** | Spec-dec path received largest benefit |
| architect_coding | REAP-246B + draft | 8.0 | 12.0 | **+50%** | Pruned MoE + draft stack |

  Hadamard rotation auto-enables in v3 when KV types are quantized (PR #21038 landed upstream as `744c0c731`); the orchestrator's prior custom `--kv-hadamard` flag is redundant and was removed. Paged attention is registry-driven via `paged_attention.enabled_threshold_gb` — no `--paged-attention` CLI flag needed. The swap was binary-only; no config or model changes. [bulk-inference-campaign.md § Package F](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign), [completed/llama-cpp-v3-upstream-rebuild.md](../handoffs/completed/llama-cpp-v3-upstream-rebuild.md)

- **Model-specific serving configurations are critical for correct behavior (2026-04-19).** Five new models each required unique configurations not documented in the codebase. Universal findings: (1) Gemma4 models need `use_chat_api + repeat_penalty 1.05 + reasoning off + KV q8_0` to avoid degenerate repetition (70-83% of responses without fix) and thought leakage; (2) Qwen3.6 needs `use_chat_api + reasoning off` to avoid `<think>` loops; (3) M2.7 needs `--jinja` for correct template (37% training data leakage without it) and must NOT use repeat_penalty (caused 52%->27% regression); (4) SG4-26b Q4KM proved irrecoverable (16.2%) due to fundamental MoE expert routing degradation at Q4 -- model deprecated and GGUF deleted. The benchmark infrastructure now supports per-model `disable_thinking`, `repeat_penalty`, and `reasoning` flags. [progress/2026-04-19](../progress/2026-04/2026-04-19.md)
## 2026-06-13 Update — Serving Gaps After Fable 5

Fable 5 confirmed the batch=1 CPU decode closure at the kernel level but found a serving-level evidence gap. The system has mature multi-instance concurrency: NUMA quartering, placement state machine, per-region locks, cross-role disjoint placement, measured contention matrix, session affinity, and reverse migration. What remains unmeasured is the eval/harness serving class: single-instance continuous batching and CPU14 `-np` sweeps were never run despite the dominant workload now being independent eval questions.

The decisive next measurements are E1/E2 from the kernel/concurrency handoff: run `-np {1,2,4,8,16}` on frontdoor and a dense control, then A/B a T1 eval against a single full instance with continuous batching versus the current cross-quarter fanout. If that shows intermediate-batch decode is not per-thread bandwidth saturated, only then write the missing 8x8 GEMM SIMD body. This separates "batch=1 closed" from "batch/eval serving untested."

Frontdoor speculative decoding is another unharvested config path. It is not a general GPU-drafter endorsement; it is the first cheap measurement that unlocks or kills several downstream hypotheses, including MoE-Spec reuse on frontdoor verification batches.

Sources: [Fable 5 kernel and concurrency](../handoffs/completed/fable5-findings-06-kernel-and-concurrency.md), [routing truth restoration](../handoffs/completed/routing-truth-restoration.md).
## 2026-06-13 Update — Stack-Prior Serving Truth

The stack-update audit established `stack_priors.yaml` as the generated serving contract for model-specific consumers. The live truth hierarchy is: orchestrator `server_mode` plus descriptors first, generated priors as the consumer contract, and research-registry/history only as provenance until explicitly projected. This matters because raw compatibility surfaces can still mention retired roles and dead ports while live serving has moved on.

Concrete current examples: frontdoor and `coder_escalation` share the Qwen3.6 server and memory owner on port `8070`, while older maps and config compatibility fields can still mention retired `8084` surfaces. Consumers that need endpoint, slots, tier, shared mmap, context, launch binary, or memory accounting should read the generated serving record or a typed helper over it; direct role/port tables are acceptable only as documented degraded fallback or legacy fixtures.

Follow-through on 2026-06-13 moved this from policy to working guardrails in active serving consumers. Vision ReAct routing now reads `worker_vision` and `vision_escalation` endpoints from stack priors, shared `server_mode` alias-port drift is caught by `validate_against_registry()`, and AutoPilot preflight health probes are generated from live stack-prior serving URLs instead of a static health-port table. The stack-prior contract now also projects launch ports, effective launch context, launch requirements, runtime/binary/KV/flag witnesses, GGUF-derived model context, architect/REAP quality, and structured thinking-control evidence. Shared-runtime alias mismatches are preserved as `role_bindings.alias_overrides` in descriptors and `evidence.alias_overrides` in stack priors rather than as `known_gaps`, so generated descriptors and stack priors now compile cleanly. A 2026-06-15 N11 cleanup refreshed active escalation docs and diagrams so current topology terminates at `architect_general`; the all-surface stack-change warning count dropped from `36` to `29` unique, with historical-doc warnings `25 -> 18`. Remaining serving-truth work is residual historical-doc/waived-fixture cleanup, descriptor-native projector/measurement refinements, high-risk consumer migrations, and swap-CI before stack changes can be fully data-only.

The 2026-06-19 wrap-up re-audited AutoPilot `health_preflight_probes` after the consumer migrations. The live preflight path already derives model-server targets from stack-prior serving URLs, while its degraded fallback intentionally consumes stack-manifest HOT/WARM auxiliary metadata and launch-mode filtering. That fallback is compatibility plumbing, not a duplicate role/port table to migrate. The same pass recorded that full stack-change checks with runtime attestation can legitimately stop while the isolated K-MEM Tulving benchmark owns stack port `8080`; generated-contract and guard checks remain the correct no-inference validation during that measurement window. A follow-up simulated worker swap witness now also proves seeding reward degraded fallback consumes swapped model descriptor throughput before the legacy static table.

Sources: [model-stack-update-pipeline-audit.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-update-pipeline-audit), [standardized-stack-update-pipeline-finalization.md](../handoffs/active/stack-lifecycle-program.md#track-standardized-stack-update-pipeline-finalization), [progress 2026-06-13](../progress/2026-06/2026-06-13.md).
## Actionable for EPYC

- **Current deployed stack** has evolved beyond the 2026-04-13 snapshot: the later Qwen3.6 consolidation moved frontdoor, coder_escalation, and worker_summarize onto shared Qwen3.6-35B-A3B Q8 mmap, and Probe B rewired architect_general to a 1x96t canonical full-machine layout. Keep the older list below as historical context only.
- **Total RAM footprint**: ~515 GB with multi-instance copies (reduced from ~701 GB after coder f16-to-Q4KM decision). Leaves ~429 GB for KV caches and OS.
- **Dynamic NUMA-aware concurrent routing** is planned but not yet implemented -- event-driven allocation based on conversation lifecycle, queue depth, escalation events, and idle timeouts.
- **Autopilot should dynamically assemble the orchestrator stack** based on workload rather than static configuration. Single-user constraints noted.
- **Monitoring**: All servers expose /health endpoint. orchestrator_stack.py status shows component health, model, port, and PID. State persists to orchestrator_state.json for graceful recovery.
## 2026-06-15 Update — Generated Serving Truth

- **Serving truth now comes from generated stack priors.** The live contract for ports, launch shape, and role aliases is projected into the generated stack-prior view, and the major consumers now read that generated truth instead of stale handwritten role/port tables. Sources: [model-stack-update-pipeline-audit.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-update-pipeline-audit), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline).
- **OpenAI `/v1/models` degraded fallback now follows the live manifest, not a frozen role tuple.** When no live stack-prior role IDs are available, `src/api/routes/openai_compat.py` now derives the fallback `/models` list from current `HOT_ROLES` / `PORT_MAP` membership at call time, keeping the compatibility surface aligned with stack truth. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline).
- **OpenAI `/v1/models` degraded fallback now tracks computed server lists.** The fallback path in `src/api/routes/openai_compat.py` now reads `HOT_SERVERS` / `WARM_SERVERS` for its compatibility role list, so the degraded surface follows the same computed launcher topology used by the CLI/status and AutoPilot preflight fallbacks while still preferring live stack-prior records when available. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/api/routes/openai_compat.py`.
- **OpenAI `/v1/models` generated-prior ordering now reuses the shared primary-port helper.** `src/api/routes/openai_compat.py` no longer keeps a route-local stack-prior port resolver; it calls the shared serving helper used by other stack-prior consumers, while preserving explicit endpoint precedence and the compatibility alias order. Sources: [progress 2026-06-19](../progress/2026-06/2026-06-19.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/api/routes/openai_compat.py`.
- **Chat-completions degraded fallback now uses launch classes instead of a static role set.** `src/chat_completions_roles.py` still prefers generated stack priors (`jinja=true` and `enable_thinking=false`), but when priors are unavailable it walks computed `HOT_SERVERS` / `WARM_SERVERS` order and admits only manifest launch classes known to use server-side chat templates in the current stack: the frontdoor shared process and the `worker_pool` explore process. Architect, ingest, vision, embedding, and warm fast-worker launch modes are excluded. Sources: [progress 2026-06-19](../progress/2026-06/2026-06-19.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/chat_completions_roles.py`.
- **CLI status and AutoPilot preflight now fall back through computed server lists instead of a role→port table.** `src.cli_orch.cmd_status()` and `scripts.autopilot.preflight_audit` now derive degraded probe/health targets from `HOT_SERVERS` / `WARM_SERVERS` while still preferring live stack-prior records when they exist. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/cli_orch.py`, `scripts/autopilot/preflight_audit.py`.
- **AutoPilot KV-compression fallback ports are manifest-derived and dynamic.** `scripts/autopilot/kv_compress.py` still prefers generated stack-prior serving records for KV-compaction targets, but its degraded fallback now derives from the live stack manifest and the legacy `PRODUCTION_PORTS` compatibility surface resolves through a dynamic helper rather than an import-time snapshot. Sources: [progress 2026-06-19](../progress/2026-06/2026-06-19.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `scripts/autopilot/kv_compress.py`.
- **Inference-tap safe-mode streaming policy is no longer an import-time snapshot.** `src/runtime/inference_tap.py` still prefers generated stack-prior memory facts and keeps the explicit manifest fallback, but `should_stream_role()` now resolves the safe non-stream role set at decision time so stack-prior or threshold changes are not frozen when the module imports. Sources: [progress 2026-06-19](../progress/2026-06/2026-06-19.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/runtime/inference_tap.py`.
- **Inference-lock exclusive/shared role policy is no longer an import-time snapshot.** `src/runtime/inference_lock.py` still prefers generated stack-prior launch facts and keeps the explicit manifest fallback, but `_is_heavy_role()` now resolves the lock role sets at decision time so stack-prior or manifest changes are not frozen when the module imports. Sources: [progress 2026-06-19](../progress/2026-06/2026-06-19.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/runtime/inference_lock.py`.
- **Chat-routing heuristic priors now degrade through the computed stack manifest.** `src/api/routes/chat_routing.py` still prefers generated stack-prior live role records, but when those records are unavailable it builds the heuristic-prior candidate universe from `HOT_SERVERS` / `WARM_SERVERS`, excludes embedding launch entries, and canonicalizes aliases instead of falling back to a fixed role tuple. Sources: [progress 2026-06-19](../progress/2026-06/2026-06-19.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/api/routes/chat_routing.py`.
- **Admission degraded fallback now derives URL/slot limits from the computed stack manifest.** `src/api.admission` still prefers generated stack-prior serving slot limits, but empty or malformed priors now recompute fallback limits from `HOT_SERVERS` / `WARM_SERVERS` at controller construction time instead of using an import-time static URL table. Embedding services are skipped so they do not participate in request admission. Sources: [progress 2026-06-19](../progress/2026-06/2026-06-19.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/api/admission.py`, `tests/unit/test_admission.py`.
- **Benchmark seeding topology fallback now degrades through the lean registry.** `scripts/benchmark/seeding_types.py` still prefers generated stack priors for default roles, role ports, model ports, and heavy-port classification, but if priors are unavailable it derives degraded topology from `orchestration/model_registry.yaml` `server_mode` records instead of a static current-stack role/port table. Sources: [progress 2026-06-19](../progress/2026-06/2026-06-19.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `scripts/benchmark/seeding_types.py`, `tests/unit/test_seeding_types_state.py`.
- **Bilinear cold-start routing model specs now degrade through model descriptors.** `orchestration/repl_memory/bilinear_scorer.py` still prefers generated stack-prior model facts, but when priors are unavailable it derives `params_b`, MoE status, and quant bits from compiled model descriptors instead of a fixed role/model feature table. Sources: [progress 2026-06-19](../progress/2026-06/2026-06-19.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `orchestration/repl_memory/bilinear_scorer.py`.
- **GraphRouter training fleet fallback now degrades through model descriptors.** `scripts/graph_router/train_graph_router.py` still prefers generated stack-prior live role records, but when priors are unavailable it builds offline training fleet nodes from compiled model descriptors instead of a static model-fleet table. Sources: [progress 2026-06-19](../progress/2026-06/2026-06-19.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `scripts/graph_router/train_graph_router.py`.
- **Generated stack summaries now canonicalize last-resort degraded role rows.** `scripts/registry/render_stack_summary.py` still prefers generated stack priors and then compiled descriptors, but if it must fall back to the raw registry it now emits only canonical current roles or generic chain aliases resolved to canonical roles. Retired serialized aliases and arbitrary auxiliary server-mode names no longer become operator/system-card live-role rows. Sources: [progress 2026-06-19](../progress/2026-06/2026-06-19.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `scripts/registry/render_stack_summary.py`.
- **Architect prewarm targets now come from stack priors.** `src/services/escalation_prewarmer.py` derives the live architect endpoint and chat-template model hint from generated stack-prior serving/model records instead of static `ARCHITECT_PORTS` and `ARCHITECT_PORT_MODEL_HINT` tables. The legacy constants remain compatibility/degraded fallback exports only; live graph escalation prewarm should follow generated serving truth. Sources: [progress 2026-06-20](../progress/2026-06/2026-06-20.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/services/escalation_prewarmer.py`.
- **Vision serving role membership now comes from stack-prior launch metadata.** `src.api.routes.vision_serving` derives the live VL role set from generated `serving.launch.modes` / `vision_type` metadata, and the chat vision routes use that helper when resolving VL endpoints and multimodal eligibility. The legacy `VISION_ROLES` export and static VL ports remain degraded fallback compatibility only; a valid generated stack-prior artifact with zero vision launch roles yields no live vision roles instead of silently restoring the legacy pair. Sources: [progress 2026-06-20](../progress/2026-06/2026-06-20.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/api/routes/vision_serving.py`, `src/api/routes/chat_vision.py`, `src/api/routes/chat_pipeline/vision_stage.py`.
- **AutoPilot system-card generation fails closed when live stack facts cannot be rendered.** `_render_system_card()` no longer falls back to checked-in `system_card.md` after generator failure. The degraded card says live role, port, tier, throughput, baseline, and trust-boundary facts are unavailable and forbids using historical docs, memories, or old logs as authoritative stack truth until `gen_system_card.py --check` passes again. Sources: [progress 2026-06-19](../progress/2026-06/2026-06-19.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `scripts/autopilot/autopilot.py`, `tests/unit/test_autopilot_system_card.py`.
- **Stack-template validation now uses live stack-prior role records for retired-role checks.** `src/config/stack_templates.py` no longer keeps a local retired-role denylist; it validates deployable template roles against the generated live-role set, so the last active-code retired-role warning is derived from serving truth instead of a hand-maintained literal list. Sources: [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), [progress 2026-06-15](../progress/2026-06/2026-06-15.md), `src/config/stack_templates.py`.
- **Dashboard contention accounting is now exact per PID, not overlap-attribution by region.** The active-count view groups held locks by `(role, PID)` so one worker no longer renders as a multiplied set of holders just because its region spans multiple quarters. Source: [progress/2026-05/2026-05-31.md](../progress/2026-05/2026-05-31.md).
- **The remaining serving question is still batch/eval serving, not batch=1 decode.** Fable 5 treats the current kernel closure as insufficient to infer continuous-batching behavior, so the next measurements are `-np` sweeps and single-instance-vs-fanout eval A/Bs rather than more same-shape kernel extrapolation. Sources: [canonical-cpu-benchmarking-methodology-draft.md](../docs/publication/canonical-cpu-benchmarking-methodology-draft.md), [public-results-draft.md](../docs/publication/public-results-draft.md).
## Open Questions

- Least-loaded routing (route to instance with shortest queue) would improve latency under uneven load but adds complexity over round-robin. Worth implementing when concurrent user count exceeds 1.
- The 122B architect could run 2 instances (2x96t) for ~2x aggregate throughput if architect becomes a bottleneck. Currently single-instance.
- WARM tier idle timeout of 300 seconds (5 minutes) may be too aggressive for bursty workloads. No telemetry on warm-tier spin-up frequency yet.
- The Qwen3.5 serving recipe (intake-152) from upstream has not been fully evaluated against our NUMA-optimized configuration.
- Tool output compression and context folding handoffs are active but not yet production-deployed, which would reduce token consumption in multi-turn serving.
- Does a future DS-7 whole-process idle-teardown profile for COLD/RARE roles (`sd_server`, `document_formalizer`) recover enough RAM to justify its cold-start re-launch cost on a single-user stack, or does earlyoom's reactive ceiling already cover every realistic pressure scenario? The 2026-07-04 DS-7 decision retained the default static-prewarm profile, so reopening this needs fresh DS-E1-equivalent evidence of material memory pressure or throughput/latency loss.
- What idle-timeout threshold separates "RARE" (idle-teardown candidate) from "WARM" (spin-down to quarter-eviction only) roles? The WARM tier's existing 300s timeout was flagged as possibly too aggressive; an idle-teardown tier would need a longer, separately telemetered threshold.
- Is llama.cpp-HIP's gfx90a decode ceiling (~62% of the 1.64 TB/s HBM roofline at fp16, but only ~33-47% at Q4_K/Q8_0) a genuine CDNA2 reference-kernel limit or a llama.cpp quantized-MMQ-dequant artifact? The fp16 result argues the quantized ceiling is a dequant artifact, but a matched quantized-vs-quantized vLLM comparison (vLLM AWQ/fp8 vs llama.cpp Q4/Q8) has not been run.
- Which GPU roles migrate first once the drafter α is measured — frontdoor residency, eval-engine acceleration, embedder/classifier host, prefill offload, or the drafter farm? Fable 5 re-ranked residency and eval-engine ahead of the drafter farm, but all placements remain gated on the N5 acceptance-rate number that GPU-side qwen35 decode does not by itself supply.
- Does GPU-side MTP head-split for `worker_general` (Gemma4-26B/31B) pay off, given the CPU MTP baseline is already ~77% acceptance-saturated (Stage-0 low-headroom, revised ceiling +10-15%)? The 2026-07-02 gemma4-31B + NEXTN GPU demo (1.44x) shows the mechanism is structurally sound but does not yet isolate the CPU-BW-released component.
- Where can MoE-Spec's budgeted-verification gain actually be deployed now that REAP is off the stack and the frontdoor runs no spec-dec? The mechanism is proven but consumer-less until frontdoor spec-dec is enabled and re-benched on its real verification batches.
## Related Categories

- [Hardware Optimization](hardware-optimization.md) -- NUMA topology and thread allocation determine serving performance
- [Local Inference](local-inference.md) -- llama-server configuration details and GGUF model management
- [Routing Intelligence](routing-intelligence.md) -- MemRL-driven routing decisions between serving endpoints
- [Speculative Decoding](speculative-decoding.md) -- acceleration methods vary per serving endpoint
- [KV Cache](kv-cache.md) -- cache management directly impacts serving memory footprint and latency
- [MoE Optimization](moe-optimization.md) -- expert reduction applied per serving role
## Source References

- [Chapter 04: Production Server Stack](/mnt/raid0/llm/epyc-orchestrator/docs/chapters/04-production-server-stack.md) -- Server topology, memory architecture, CLI operations, concurrent inference sweep
- [Chapter 02: Orchestration Architecture](/mnt/raid0/llm/epyc-orchestrator/docs/chapters/02-orchestration-architecture.md) -- Agent tiers, escalation flows, worker pool design
- [Chapter 01: Runtime Environment](/mnt/raid0/llm/epyc-orchestrator/docs/chapters/01-runtime-environment.md) -- Feature flags, hierarchical config, environment variables, NUMA tuning
- [NUMA Orchestrator Deployment](/workspace/handoffs/completed/numa-orchestrator-deployment.md) -- Deployed configuration, round-robin routing, mlock setup
- [REAP MoE Expert Pruning](/workspace/handoffs/completed/reap-moe-expert-pruning.md) -- historical 246B REAP coding-architect experiment, superseded by live `architect_general` topology
- [Chapter 08: Cost-Aware Rewards](/mnt/raid0/llm/epyc-inference-research/docs/chapters/08-cost-aware-rewards.md) -- Infrastructure error handling, cost normalization per serving role
- [Attention Matching KV Compaction](/workspace/handoffs/active/long-context-program.md#track-attention-matching-kv-compaction) -- L1-L4 merged, passive KV compression
- [Progress 2026-03-21](/workspace/progress/2026-03/2026-03-21.md) -- Worker swap to 30B-A3B, registry updates
- [Qwen3.6 Production Upgrade](/workspace/handoffs/completed/qwen36-production-upgrade.md) -- intake-387/391, drop-in architecture, throughput benchmarks (25.6-76.8 tps), preserve_thinking feature, quality benchmark in progress
- [Progress 2026-04-19](/workspace/progress/2026-04/2026-04-19.md) -- Five-model quality benchmark campaign, per-model serving config discovery (Gemma4/Qwen3.6/M2.7/SG4), SG4-26b Q4KM deprecation, benchmark infrastructure upgrades
- [Progress 2026-05-31](../progress/2026-05/2026-05-31.md) -- Dashboard active-count over-report fix; exact per-PID holder-instance accounting for contention metrics
- Intake entries: 22 results across intake index and handoffs including Qwen3.5 serving recipe (intake-152), DFlash speculation (intake-158), REAP models (intake-181/184/186), and 7 active/completed handoffs
- [intake-424](https://github.com/m0at/rvllm) rvllm -- Rust/CUDA+JAX/XLA engine, H100 +24% over vLLM at B=128, EAGLE-3 (450M draft K=5), validates no-framework philosophy. GPU-only, reference bookmark for hardware acquisition.
- [rvllm deep-dive](../research/deep-dives/rvllm-gpu-inference-reference.md) -- Benchmark reference data (Gemma 4 31B: 8786 tok/s H100 FP8), CUDA graph capture strategy, draft/target ratio 1.5%
- [Model Stack Update Pipeline Audit](../handoffs/active/stack-lifecycle-program.md#track-model-stack-update-pipeline-audit) -- generated stack-prior contract for serving endpoints, ports, slots, hot/warm status, shared mmap ownership, context limits, and launch requirements.
- [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) -- current stack-change warning baseline and active escalation-topology doc cleanup through `8221971`.
- [Progress 2026-06-15](../progress/2026-06/2026-06-15.md) -- N11 doc-only validation that reduced all-surface warnings from 36 to 29 unique.
- [Dynamic Stack Concurrency](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency) -- prewarm footprint (~22 instances / ~653 GB / mlock), DS-6 quarter-eviction vs DS-7 whole-process idle-teardown profile distinction, earlyoom complementarity, DS-E1 evidence-packet gate (`dynamic_stack_evidence_packet.py`), and the clean-window KV harness.
- [intake-701 — drove](https://github.com/cleanunicorn/drove) -- local model server manager (lazy-load OpenAI-compatible proxy for llama.cpp + ONNX ASR). External, tiny single-maintainer repo, observations only. Its `/v1/audio/transcriptions` ASR facade is already shipped here (`whisper_server.py` + `start_whisper`); surviving idea = optional DS-7 proactive idle-teardown of COLD/RARE roles. `verdict: adopt_patterns`.
- [GPU-Drafter on MI200 investigation](../handoffs/archived/gpu-drafter-mi200-investigation.md) -- the 2026-07-02 MI210 advancement (HIP build verified on gfx90a, GPU-side gemma4-31B + NEXTN MTP at 43.25 t/s/1.44x/59.7% accept, clean qwen35 GPU decode, Qwen3-8B vLLM-vs-llama.cpp fp16 head-to-head), the additive latency-tier thesis (GPU lifts hot frontdoor/drafter path, CPU tiers stay), and the N5 frontdoor-drafter α gate that all GPU placements depend on.
- [GPU Acceleration Path](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path) -- CPU+GPU hybrid MoE serving survey and the MI210-install status header; establishes the GPU serving tier as additive to (not a replacement for) NUMA CPU serving, and the Fable-5 residency→eval-engine→drafter placement re-ranking.
- [2026-07-02 ROCm MI210 vLLM / gfx90a deep-dive](../research/deep-dives/2026-07-02-rocm-mi210-vllm-gfx90a.md) -- the two-binary GPU discipline (llama.cpp-HIP production engine vs vLLM measurement instrument), the confirmed gfx90a support matrix (Triton/FA-2/vLLM-core cover the card; AITER/MORI/DeepEP do not → reference-kernel vLLM), and the ROCm-6.2 fp8/ABI build risks. Cites [intake-759 — ROCm/aiter](https://github.com/ROCm/aiter) (gfx90a absent from matrix; vendor ceiling ref only), [intake-760 — ROCm/triton](https://github.com/ROCm/triton) (first-class gfx90a), intake-761 (ROCm/flash-attention), intake-762 (vLLM Dockerfile.rocm), intake-763 (vLLM v0.6.5 ROCm docs).
- [MoE-Spec CPU spec-dec integration](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration) -- [intake-491 (Mamba drafters)], the budgeted-expert verification mechanism (REAP-246B +15.2%/B=40, Coder-30B +7.3%/B=64), and the 2026-06-12 finding that the mechanism now has no live serving consumer (REAP removed, frontdoor spec-dec off). Cites [MoE-Spec arXiv:2602.16052](https://arxiv.org/html/2602.16052v1) and [REAP arXiv:2510.13999](https://arxiv.org/abs/2510.13999).
- [Launcher NUMA-mode gating](../handoffs/completed/launcher-numa-mode-gating.md) -- `--numa-mode {full,quarter,both}` flag (COMPLETE 2026-07-05); default flipped to `quarter` (`01d14301`) so `start --only worker_general` no longer silently launches overlapping full+quarter instances (~1.5× oversubscription, measured 76.5→9 t/s collapse @ load-420 on 2026-05-08).
- [Capability Registry & Promotion](../handoffs/active/stack-lifecycle-program.md#track-capability-registry-and-promotion) -- W0 workload-class tagging closed (live `ChatRequest.workload_class`), W2 generated Action-Availability + A-by table adopted, W3 safe role-restart applicator strict-scope hardening (explicit-affected-roles + smoke-check gates, batched-restart trial protocol); W3/W4 gated on `evidence-plane-ledger.md` Phase 1, no capability promoted.
- [Standardized Stack-Update Pipeline Finalization](../handoffs/active/stack-lifecycle-program.md#track-standardized-stack-update-pipeline-finalization) -- canonical `stack_change_pipeline.py check --run-promotion-gate` caught stale generated stack-prior `source_artifacts` after launcher/registry source changes (2026-07-04 → 181 tests; 2026-07-05 `a0377110` metadata-only regen → 181 tests); guard inventory `consumer_surface_count=13`, `rule_count=27`, `exceptions: []`.
- [MoE-on-GPU aggregate deployment wins brief](../handoffs/completed/moe-aggregate-deployment-wins-brief.md) -- OBSERVATION-grade (no P-GPU-1, operator production-hold) MI210 gemma-26B-A4B config wins: `-fa 1` for aggregate B≥8 (peak bf16-fa1 @B128 = 1548 t/s, ~2.75× prior anchor), bf16-for-aggregate / Q8-for-single-stream crossover B≈16–24; L1-MoE mmid dispatch and MoE-decode MTP falsified as levers.
- [Progress 2026-07-04](../progress/2026-07/2026-07-04.md) -- DS-7 static-prewarm profile decision, capability-registry W3 strict restart contract, MI210 aggregate campaign summary, v6 `/slots` dashboard-stream regression fix + SSE multiplex.
- [Progress 2026-07-05](../progress/2026-07/2026-07-05.md) -- launcher NUMA default checkpoint (`01d14301`), stack-prior source-fingerprint repair (`a0377110`), AutoPilot current-code-guard restarts.
## 2026-04-23 Additions — Single-instance throughput backlog

Deployment has leaned hard on NUMA 4-way multi-instance aggregate throughput (6.7× frontdoor). This makes concurrent-session aggregate great but leaves single-session interactive use at 14.2 t/s on 30B-A3B — the user-visible slow path. Three new handoffs target single-session decode specifically, under a new backlog index:

- **[CPU Inference Optimization Index](../handoffs/archived/cpu-inference-optimization-index-history-through-2026-06-19.md)** — forward-looking backlog umbrella listing all 14 unimplemented CPU throughput techniques (CPU1–CPU14), with dependency graph, composition matrix, and the 460 GB/s BW ceiling as physical cap. Start gate: CPU3 Phase 0 baseline (uncore counters + barrier profiling on 30B-A3B 192t).
- **[Intra-Process Tensor-Parallel Decode](../handoffs/completed/intra-process-tensor-parallel-decode.md)** — the largest single lever: shard each matmul across 12 CCDs with shared-L3 reduction and next-layer prefetch comm-hiding. Closes the 1×instance vs N×instance gap for single-session. Projected 2–5× single-instance depending on NPS mode. Would take 30B-A3B from 14 t/s → 28–70 t/s single-session. No known CPU prior art; GPU TP pattern ported to CPU.
- **[Single-Instance System Tuning](../handoffs/completed/single-instance-system-tuning.md)** — NPS mode audit (NPS2 current, NPS4/L3aaN candidates), THP (`madvise`→`always`), 1 GB hugepages, IRQ affinity, per-CCD sync primitive (replaces GGML global barrier), SMT, weight replication. Projected 15–40% alone. Some items (NPS, SMT) require reboot windows; others are zero-cost sysctls.

Composition: TP × GEMV ukernel × system tuning multiply up to the 460 GB/s BW ceiling. Realistic 2.5× TP × 1.75× ukernel × 1.25× tuning = 5.5× single-instance; stretch 5× × 2.5× × 1.4× = 17.5× but clipped by ceiling on most production models. Beyond the ceiling requires reducing weights-read-per-token (KV work, speculation, sparsity).

What this does NOT replace: the NUMA 4-way multi-instance deployment for concurrent sessions stays. TP sharding changes what "full-speed instance" means; the ConcurrencyAwareBackend routing architecture is unchanged.
## 2026-04-23 late-session update — CPU2 falsified, 96t whole-machine opportunity found

> **Label correction 2026-07-30** (annotation; no measurement changed): this section originally
> called the 96-thread arm "96t pinned to NUMA node 0". `taskset -c 0-95` is **all 96 physical
> cores of the whole machine**, not one node — a node on this NPS4 host is 24 physical cores
> (`node0 = 0-23,96-119` … `node3 = 72-95,168-191`), and even under the NPS2 BIOS live in April a
> node was `0-47,96-143`. The `stack_numa.py` names `NUMA_NODE0` / `NUMA_NODE1` carry the same
> NPS2-era misnomer and each span two NPS4 nodes. The 49.11 t/s result is therefore a
> **full-machine** number, consistent with the 2026-07-30 finding that canonical placement is
> `taskset -c 0-95` + `numactl --interleave=all`. See
> [`numa-placement-defect-20260730`](../handoffs/active/numa-placement-and-contention.md#track-numa-placement-defect-20260730).

Phase 0 of the CPU optimization pickup (see `hardware-optimization.md` §2026-04-23 late-session) changes the serving story in two ways:

1. **The 1.75× ukernel factor in the composition above is falsified by measurement**. AVX-512VNNI port of the hottest Q8_0 decode function (`ggml_vec_dot_q8_0_q8_0`) delivered +1.7% end-to-end at 96t (not 1.46×), because quantized decode is BW-bound on this hardware — perf samples inside the dot loop are DRAM-wait, not ALU-bound. Revised composition is 2.5× TP × **1.0× ukernel** × 1.25× tuning = 3.1× single-instance. Still valuable; just smaller.

2. **A new single-instance operating point emerged: 96t on the whole machine** *(originally written "96t pinned to NUMA node 0" — see the correction above).* On Qwen3-Coder-30B-A3B Q4_K_M (canonical baseline), 96t taskset = **49.11 t/s** (quiet host, stddev 0.08) vs production worker_general 1×24t = 39.1 t/s. **+26% single-session decode with zero code change.** Worth a production sweep before the CPU1 TP-sharding Phase 1 prototype (because: simpler to deploy, 0-cost validation, independent of CPU1 outcome).

| Config | Qwen3-Coder-30B-A3B Q4_K_M t/s | Notes |
|---|---|---|
| 1×24t (worker_general current) | 39.1 | Production |
| 1×48t | 39.6 | Barrier-bound, no gain over 24t |
| **1×96t taskset 0–95 (whole machine, all physical cores)** | **49.11** | **+26% vs current production; unmeasured before today** |
| 4×48t NUMA-pinned (frontdoor style) | 95.8 aggregate | Aggregate throughput across 4 sessions |
| 1×192t `--numa distribute --mlock` | 18.7 | Cross-NUMA penalty dominates |

CPU1 TP-sharding (gate passed) would close the 49→95 single-session gap via CCD-local weight sharding + per-CCD pools + reduction-during-barrier-window prefetch. CPU4 per-CCD sync primitive (promoted to HIGH on the 32–45% barrier-cost measurement) is an independent lever that could recover barrier idle time.

Action for `dynamic-stack-concurrency.md` / routing owner: benchmark 1×96t whole-machine (`0-95` + `interleave=all`) under realistic concurrent load; verify KV scaling; verify multi-instance aggregate doesn't regress if adopted as a single-session fast path. Task #10 tracks.
## 2026-04-24 — Concurrent-split sweep dominates: +110% production throughput available

**Bigger finding**: going the OPPOSITE direction from "1×96t single" — splitting the socket into MORE smaller concurrent instances — delivers the largest production gain in this work stream. SMT-paired splits measured:

| Model | 4×48t (current) | Peak split | Aggregate gain |
|---|---|---|---|
| Qwen3.6-35B-A3B Q8 (frontdoor class) | 64.3 | **48×4t = 135.1 t/s** | **+110%** |
| Qwen3.6-27B Q8 (dense hybrid) | 6.6 | **48×4t = 15.4 t/s** | **+133%** |
| Qwen2.5-Coder-32B Q4 (dense) | 13.6 | **32×6t = 20.0 t/s** | **+47%** |

35B-A3B Q8 at 48×4t hits **~100% of the 460 GB/s BW socket roofline**. Dense Q4 peaks earlier (32×6t) because at 48×4t per-instance compute is too small to saturate that instance's BW share. Optimal split is model-specific.

**This is a config-only change to `orchestrator_stack.py`** — replace 4×48t quarters with N×N-phys-SMT-paired instances. Orchestration overhead grows (48 llama-server processes per role × 3 roles = 144 processes); health checks, rolling restarts, log aggregation need updates. Per-session throughput at 48×4t is ~2.8 t/s on 35B-A3B (135/48), so this is strictly for **concurrent workloads** — single-user interactive routes stay on 1×48t or 1×96t.

**Autopilot implications**: `project_autopilot_stack_assembly.md` memory predicted dynamic mode switching would matter. Today validated with hard numbers: the stack should switch between single-session modes (1×48t / 1×96t for ~27 t/s/user interactive) and concurrent-split modes (48×4t for 135 t/s aggregate across N users) based on real-time load.

Deep-dive: `research/deep-dives/cpu-96t-production-sweep-2026-04-24.md`. Auto-memory: `project_concurrent_split_throughput.md`.
## Disaggregated prefill/decode literature audit (2026-04-26)

Research-intake batch indexed the disaggregation lineage: DistServe (intake-459, arXiv:2401.09670, OSDI'24, 4.48× throughput), Splitwise (intake-460, arXiv:2311.18677, ISCA'24, 1.4× at 20% lower cost), Mooncake (intake-472, arXiv:2407.00079, FAST'25, 525% throughput on long-context Kimi production traces). All three split prefill (compute-intensive, latency-tolerant) onto one machine pool and decode (memory-bandwidth-bound, latency-critical) onto another, with KV migration over high-bandwidth back-plane (NVLink / InfiniBand). Foundational scheduler literature also indexed: ORCA (intake-468, OSDI'22, iteration-level scheduling + selective batching — the abstraction underpinning vLLM/SGLang/TRT-LLM continuous batching).

**Tier 2b critique mattered.** Disaggregation can REGRESS 20-30% on small/short workloads (BentoML handbook; vLLM disagg_prefill docs explicitly state "does not improve throughput" — it trades throughput for TTFT/SLO interference reduction). NVIDIA's "Beyond the Buzz" (arXiv:2506.05508, Jun 2025, first systematic study) shows disagg only wins on prefill-heavy traffic + larger models with dynamic rate matching + elastic scaling; static splits lose. EPYC's xGMI inter-socket bandwidth (~64 GB/s/dir) is ~14× lower than NVLink, making the KV-transfer tax proportionally worse on CPU. Single-user CPU regime is the opposite of the multi-tenant GPU regime where DistServe/Splitwise were validated.

**The CPU-appropriate alternative is chunked prefill, not disagg.** Sarathi-Serve (intake-048, OSDI'24, **already_integrated** upstream) achieves the same prefill/decode interference elimination via chunked-prefill + decode-piggybacking hybrid batches — no KV migration, no high-bandwidth interconnect requirement. Sarathi authors explicitly note disagg "could be challenging in the absence of high-bandwidth interconnects." Two CPU backlog tracks now reflect this finding: CPU16 (`numa-prefill-decode-disaggregation.md` — feasibility-gated stub with Tier 2b counter-evidence pre-recorded; Phase 0 = empirical xGMI BW falsification) and CPU17 (`sarathi-serve-cpu-evaluation.md` — chunked-prefill eval, the cheaper path likely to obsolete CPU16). See [`cpu-inference-optimization-index.md`](../handoffs/archived/cpu-inference-optimization-index-history-through-2026-06-19.md) ⚑ START HERE block.
## 2026-04-26 critique-integration addendum

Serving-side CPU optimization now follows a strict wave pipeline:

1. CPU20 protocol gate (benchmark rigor/revalidation)
2. CPU21 + CPU24 attribution (runtime matrix + uncore/fabric counters)
3. CPU22 mechanism work (dynamic MoE load balancing)
4. CPU23 regime matrix (2K/8K/32K + interference), including this Sarathi-serving path

Implication for serving decisions: treat any decode-only or single-regime conclusion as provisional until CPU23 coverage completes.
## Updates — 2026-04-28

This update consolidates dynamic stack concurrency Phases B–D status, revisits the 2026-04-24 concurrent-split throughput finding through the lens of dynamic stack assembly, and indexes SGLang's slot-promotion serving primitives (intake-490) as architectural lessons for hybrid SSM serving on CPU.

### Dynamic stack concurrency Phases B–D done (2026-04-26)

Per [`dynamic-stack-concurrency.md`](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency):

- **Phase B (orchestrator pre-warm) — done.** Orchestrator detects upcoming role demand and spawns instances ahead of first request, hiding cold-start (~30-90s for large models).
- **Phase C (KV migration) — done.** Validated the path for migrating KV state across instance boundaries when concurrent split mode is reconfigured. Used by Phase D under load to avoid full prompt re-prefill.
- **Phase D (load-aware mode switching) — done.** Pre-warm + KV migration validated together; the orchestrator can switch between single-session (1×48t / 1×96t) and concurrent-split (48×4t) modes based on real-time queue depth without dropping in-flight sessions.
- **Phase E (autoresearch exploration) — ready.** Exploration of the mode-switching policy space (which thresholds, which quality gates) is queued. Folds into AR-3 Package D as a NumericSwarm parameter sweep.
- **Phase F1 (cross-NUMA anchor pool) — blocked on AM compaction P2 → KVCOMM dependency.** F1 requires KV-compaction-aware migration across NUMA boundaries; AM compaction P2 must land first.

### Concurrent-split throughput +110% gain (2026-04-24 finding)

Recorded earlier in this wiki at the 2026-04-24 section; reframed here through the dynamic-stack lens:

- Qwen3.6-35B-A3B Q8 at 48×4t = **135.1 t/s aggregate** (+110% vs 4×48t baseline 64.3 t/s), saturating ~100% of the 460 GB/s BW socket roofline.
- **Configuration-only change** to `orchestrator_stack.py`; no kernel work, no model change. Routes to concurrent workloads only.
- Single-session interactive routes stay on 1×48t or 1×96t (single-user latency floor). Mode switching is per-role.
- **Implication**: dynamic stack assembly should switch modes based on real-time load, validated empirically by Phase D pre-warm + KV migration. The autopilot's `project_autopilot_stack_assembly.md` predicted dynamic mode switching would matter; today validated with hard numbers and production-deployed via Phases B–D.

### SGLang slot-promotion serving framework (intake-490)

Per intake-490, SGLang ships hybrid Mamba+Attention slot-promotion serving primitives. Indexed as **architectural-lessons reference**, NOT a target adoption:

- **Primitives**: MambaRadixCache (radix-tree cache for Mamba state), layer-ID remap to skip KV for linear layers, CUDA-VMM-backed elastic Mamba/KV pool, PD-disaggregation State Transfer Channel (cross-instance state migration).
- **CUDA / H200 targeted.** TP=2, FP8 weights, CUDA VMM. **None of the kernel-level wins port directly to llama.cpp CPU.**
- **Architectural lessons that translate**: host-RAM accounting on EPYC for hybrid SSM serving (Mamba state has different lifecycle than attention KV; conflating the two in `mlock` accounting causes either over-allocation or false-positive OOM under load). Cross-link to `wiki/ssm-hybrid.md` for hybrid-model serving notes.
- **EPYC verdict**: `adopt_patterns` (extract HybridReqToTokenPool, HybridLinearKVPool, MambaRadixCache, Elastic Memory Pool as **reference design** for host-RAM accounting); NOT `adopt_component`. The CUDA-VMM-backed pool has no CPU equivalent (mmap + numactl is the closest analogue, but the elasticity story is different).
- **Closure-inflation guard**: SGLang validates that hybrid-model serving needs explicit per-state-class accounting. We are extracting the design pattern, not claiming we have a SGLang-class serving framework.

### Sources

- [`handoffs/active/numa-placement-and-contention.md`](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency) — Phases B–D done, Phase E ready, Phase F1 blocked on AM compaction P2 → KVCOMM
- 2026-04-24 concurrent-split sweep deep-dive: `research/deep-dives/cpu-96t-production-sweep-2026-04-24.md`
- Auto-memory: `project_concurrent_split_throughput.md`
- intake-490 (SGLang slot-promotion serving) — architectural-lessons reference, NOT adopt_component; cross-link to `wiki/ssm-hybrid.md`
## 2026-05-04 Update — architect_general 1× canonical wiring + orchestrator host_prereqs

### architect_general wiring change LANDED

Probe B (2026-05-04) found Qwen3.5-122B-A10B Q4_K_M production wiring (`numa_instances: 2 / numa_ports: [8083, 8183] / --numa distribute -t 96 / 4.3 t/s/instance / 8.6 t/s aggregate`, set 2026-03-29) is suboptimal in BOTH dimensions vs canonical-recipe alternatives:

| Wiring | per-instance t/s | Aggregate | Best for |
|---|---|---|---|
| 1× canonical 96t + c2 env | 12.19 ± 0.05 | **12.19** | single-user, slots=1 (+184% per-request) |
| 2× per-NUMA-node 24t + c2 | 4.19, 4.27 | 8.47 | matches old 2× cross-NUMA |
| 4× per-NUMA-node 24t + c2 | 4.15-4.25 | **16.86** | 4+ concurrent batch (+96% aggregate) |
| Production prior (2× --numa distribute) | 4.30 | 8.60 | suboptimal in BOTH dimensions |

Wiring change LANDED in `epyc-orchestrator` commit `64101fd`:

- `NUMA_CONFIG["architect_general"]`: collapsed from 2 instances to 1 instance using new `NUMA_FULL = ("0-95", 96)` constant (96 physical cores, no SMT, all 4 NPS4 nodes).
- Added `numactl_policy: "interleave=all"` field — `_numa_prefix()` now wraps launch with `numactl --interleave=all --` ahead of taskset for canonical-recipe roles.
- `HOT_SERVERS` port 8183 entry removed.
- `model_registry.yaml`: `numa_instances: 2 → 1`, `numa_ports: [8083, 8183] → [8083]`, `throughput: 4.3 → 12.19`.

Restart-verified 2026-05-04: `/proc/PID/numa_maps` shows `interleave:0-3` evenly across N0/N1/N2/N3, env block correctly applied (OMP stack + GGML_NUMA_REPACK_INTERLEAVE=0), VmLck = 73.36 GB.

### Orchestrator host_prereqs enforcement (NEW)

`apply_host_prerequisites()` wired into `cmd_start` audits and (with sudo -n) auto-fixes:

- sysctls: `kernel.numa_balancing=0`, `kernel.perf_event_paranoid=1`
- THP: `enabled` and `defrag` both `always`
- CPU governor: `performance`

Refuses to launch on prereq failure unless `--skip-host-prereqs` flag is set. Drift report + fix attempt + re-audit.

`build_launch_env(role, base_env)` merges canonical OMP env stack (`OMP_PROC_BIND=spread`, `OMP_PLACES=cores`, `OMP_WAIT_POLICY=active`) into every llama-server launch — without these, post-reboot Coder-30B drops 17 → 48.8 t/s per `feedback_omp_env_stack_required`. Per-role GGML_* env block from `_ROLE_ENV_BLOCKS` dict (sourced from `model-registry-v5-deployment-draft.yaml`):

| Role | env block | Source |
|---|---|---|
| worker | CPU1 3-flag stable | CPU21 P3 isolation |
| frontdoor | EP stack (5 GGML_EP_* vars) | EP +17% honest baseline |
| **architect_general** | **GGML_NUMA_REPACK_INTERLEAVE=0** | Probe B 2026-05-04 |
| architect_coding | (default v5) | Probe B 2026-05-04 confirmed |
| hybrid_ssm_dense | CPU1 + mbind-off (c3) | Nemotron-9B-v2 +8.9% pp512 |
| hybrid_ssm_moe / dense_q8 / dense_q4 | (default v5) | per arch class probes |

Production aliases routed automatically: `coder_escalation/worker_summarize/thinking_reasoning/toolrunner` → `worker`; `ingest_long_context/formalizer` → `architect_general`; `general_gemma_3_27b_it_qat` → `dense_q4`.

### `--draft-p-split` flag stripped from v5 binary (orthogonal fix)

`production-consolidated-v5` binary no longer accepts `--draft-p-split` (tree speculation removed during the v5 kernel push). `build_server_command` was emitting it unconditionally for spec-decode roles, blocking architect_general startup. Fixed in commit `9b8143e` by gating both emission sites behind `if False` with comments preserving the historical context (Coder Q4KM tree was +2.7% at 48t; hybrids tree harmful -25% to -40%). Default behavior with the flag stripped is linear-only spec-decode, which matches the registry's intent (all 4 spec-decode roles configured with `p_split=0` = linear).

### Spec-decode crash on Qwen3.5 hybrids (still open)

After fixing `--draft-p-split`, architect_general comes up healthy but live decode crashes via `common_speculative_state_tree::draft` → `GGML_ASSERT(logits != nullptr)`. This is a **pre-existing** spec-decode bug on Qwen3.5/3.6 hybrid architectures — memory entry `feedback_qwen35_27b_architecture` already documented "CPU spec-dec architecturally foreclosed by GDN verification wall". The v5 binary appears to have introduced an assertion crash on top.

Workaround: clear `draft_model:` field for `architect_general` in registry. Loses spec-decode advantage but makes the role serviceable. The 12.19 t/s Probe B number (no spec-decode) is what the role would deliver under the workaround. Actual investigation of the bug is open.

### Sources (2026-05-04)

- `epyc-orchestrator` commits `64101fd` (wiring), `4155d1c` (host_prereqs + per-role env), `9b8143e` (--draft-p-split fix)
- [`handoffs/active/model-registry-v5-deployment-draft.yaml`](../handoffs/active/model-registry-v5-deployment-draft.yaml) — `host_prerequisites` + per-role env blocks; status PARTIAL APPLIED 2026-05-04
- [`progress/2026-05/2026-05-04.md`](../progress/2026-05/2026-05-04.md) — full session including restart verification
- [`data/cpu_optimization/2026-05-04-qwen35-122b-arch-probe/findings_phase2.md`](../repos/epyc-inference-research/data/cpu_optimization/2026-05-04-qwen35-122b-arch-probe/findings_phase2.md) — wiring revalidation
## 2026-05-24 — Test-time-compute techniques (OptiLLM intake): DeepConf built + validated NEGATIVE on CPU

`/research-intake` of OptiLLM (intake-601) + expansion (CoT-Decoding intake-602, DeepConf intake-603, Sharma theory intake-604). Full analysis + autopilot-scope determination in [`research/deep-dives/optillm-test-time-techniques.md`](../research/deep-dives/optillm-test-time-techniques.md).

**OptiLLM is a pattern reference, not a usable dependency.** Its high-value local techniques (DeepConf, CoT-decoding, entropy-decoding, AutoThink, ThinkDeeper) are HuggingFace-transformers-only (in-process model + activation hooks) and do NOT run over llama-server endpoints. AutoThink steering needs layer-19 activation injection (infeasible without our own fork-level steering); only its complexity-classifier idea is portable. API-level techniques (MCTS, self_consistency, PlanSearch, RTO, MARS) do work over llama-server; BoN/MoA/CEPO degrade because llama.cpp lacks the `n` multi-sample param. Apache-2.0 but has unfixed RCE issues (z3/code-exec plugins) — never import those.

**DeepConf (arXiv:2508.15260) — built, validated, NOT adopted.** Reimplemented the offline variant (confidence-weighted self-consistency from per-token top-k logprobs) on `epyc-orchestrator` branch `feat/p21a-deepconf` (default-OFF `Features.deepconf`, 41 tests). Sanity-checked against live Qwen3.6-35B-A3B (thinking ON, 4 hard multiplications × 6 traces):

| Metric | Result |
|---|---|
| Plain majority | 3/4 |
| DeepConf confidence-weighted vote (top-50%) | 3/4 — identical to majority |
| Top-1 confidence (DeepConf's filtering signal) | **1/4** |
| Correct-vs-wrong confidence gap | **−0.158 (anti-correlated)** |

The model is systematically **overconfident on wrong short answers** (e.g. `529`@13.7 outscored correct traces), so on our CPU/Qwen3 stack confidence-filtering *hurts* and confidence-weighted voting *degenerates to plain majority* — zero accuracy gain for N× generation + `n_probs` overhead (~58 s/trace). **Verdict: do not wire into the orchestrator or autopilot** (autopilot `program.md` gate updated to permanent do-not-wire). The branch is preserved as a default-OFF reference, not merged. Confirms the candidate-bounded / "confidently wrong" / verification-overhead criticisms logged at intake. CoT-decoding (intake-602) + DeepConf-online remain unbuilt fork-level work, gated on a BW roofline; the OptiLLM-style method-selection axis (intake-601, P21.B) is a separate future track.

### Sources (2026-05-24)

- [`research/deep-dives/optillm-test-time-techniques.md`](../research/deep-dives/optillm-test-time-techniques.md) — full deep-dive + autopilot-scope + P21.A outcome
- `research/intake_index.yaml` intake-601..604 (committed `27e86f0`)
- `epyc-orchestrator` branch `feat/p21a-deepconf` (`d894fd5` module+flag, `3f4eaee` runner+adapter+tests) — default-OFF, not merged
- [`handoffs/active/routing-and-optimization-index.md`](../handoffs/active/routing-and-optimization-index.md) P21 (A1 done / A2 negative / A3 do-not-proceed)
- [`handoffs/active/context-and-token-economy.md`](../handoffs/active/context-and-token-economy.md#track-per-request-reasoning-budget), [`handoffs/active/routing-program.md`](../handoffs/active/routing-program.md#track-routing-intelligence) — research-intake updates
## 2026-05-25 — Within-role full↔quarter placement is unmodeled (architectural gap)

`ConcurrencyAwareBackend` (`epyc-orchestrator/src/backends/concurrency_aware.py`) and `ContentionGate` (`src/scheduling/contention_gate.py`) admit and place requests by lock availability + NUMA disjointness, but they do NOT model the within-role full↔quarter cpuset overlap relation. For each role with `full + N quarters` deployed, the dispatcher tries full first (via non-blocking try-acquire), then falls through to NUMA-disjoint quarters first, overlapping quarters last. The `same_role` matrix verdict in `orchestration/contention_matrix.yaml` is a single `allow / block / n/a` value with no instance-pair granularity — it was measured for quarters-only co-placement, not full+quarter.

Concrete failure modes per role (cpu_list source: `scripts/server/stack_numa.py:NUMA_CONFIG`):

> *2026-07-30: `NUMA_NODE0` (`0-47,96-143`) and `NUMA_NODE1` (`48-95,144-191`) are NPS2-era names
> and are **not** single NUMA nodes — each spans two of this host's four NPS4 nodes
> (`node0 = 0-23,96-119` … `node3 = 72-95,168-191`). The overlap arithmetic in the table below is
> unaffected (it is core-id disjointness, not node identity), but read the labels as cpusets.*

| Role | Full cpu_list | Disjoint quarters | Safe-without-migration N |
|---|---|---|---|
| frontdoor | NUMA_NODE0 (0-47) | q2(48-71), q3(72-95) | 3 (full+q3+q2); N=4 forces q1 onto NUMA_NODE0, overlap |
| ingest_long_context | NUMA_NODE0 (0-47) | q2, q3 | 3 |
| vision_escalation | NUMA_NODE1 (48-95) | q0(0-23), q1(24-47) | 3 |
| worker_general | NUMA_FULL (0-95) | (none) | 1 — full covers every quarter |
| architect_general | NUMA_FULL (0-95) | n/a (single instance) | 1 |
| worker_vision | NUMA_Q0B (24-47) | n/a (single instance) | 1 |

The KV save/restore HTTP plumbing IS in place: `_slot_save()` (`concurrency_aware.py:69-88`), `_slot_restore()` (90-108), `_slot_erase()` (111-120), `_migrate_kv()` (436+). It is wired into both legacy `_select` (trigger at 314-319) and per-region-locks `_dispatch` (trigger at 636-682). The trigger is "different session takes over full while old session has no quarter affinity yet" — session-handover-based, NOT load-transition-based. The right trigger for contention avoidance is "load grew past the safe-with-full threshold → evict in-flight full session to a disjoint quarter before admitting the new request."

The 2026-05-25 `AUTOPILOT_EVAL_CONCURRENCY=4` regression made this concrete: autopilot's eval tower previously dispatched sentinels serially (`eval_tower.py:421-498` plain for-loop with shared httpx.Client), so the dispatcher never saw concurrent traffic and quarters sat idle. Adding a `ThreadPoolExecutor` fan-out to 4 surfaced the gap — 4-way frontdoor lands on full + q3 + q2 + q1, and q1 CPU-overlaps full → contention.

Closure plan: 7-phase handoff [`within-role-placement-state-machine.md`](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine). WP-0 reverts the 4 → 1 default. WP-1 adds `max_safe_concurrency(role)` topology-derived cap. WP-2 builds a placement state machine (queue-instead-of-overlap, no migration). WP-3 wires the load-transition forward migration trigger using the existing `_migrate_kv` primitives. WP-4 adds reverse migration (quarter→full when load drops, with cooldown + thrash guard). WP-5 handles full-machine roles. WP-6 re-benches `same_role` with instance-pair granularity. WP-7 production rollout. Each phase ships behind an env flag with a metric gate.

### Sources (2026-05-25)

- [`handoffs/active/numa-placement-and-contention.md`](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine) — NEW 2026-05-25 — 7-phase handoff
- [`handoffs/completed/cross-role-bw-aware-routing.md`](../handoffs/completed/cross-role-bw-aware-routing.md) — direct predecessor; Phases A-F shipped the matrix, gate, per-region-locks dispatcher; Phase E KV migration under PER_REGION_LOCKS was deferred as design-only follow-up (this gap)
- [`handoffs/active/numa-placement-and-contention.md`](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency) — owns the KV save/restore mechanics + DS-6/DS-7 quarter scheduler; reused by new handoff
- `epyc-orchestrator/orchestration/contention_matrix.yaml` — same_role schema gap is documented in the new handoff
- `epyc-orchestrator/src/backends/concurrency_aware.py:228-269` (`_compute_quarter_preference`) — already orders quarters by NUMA-disjointness; only the candidate priority is overlap-blind
- `progress/2026-05/2026-05-25.md` Session 10 — full session log with concrete cpu_list table

### 2026-05-26 update — WP-0..WP-4 + WP-5 scaffold IMPLEMENTED

The architectural gap documented above (within-role full↔quarter overlap unmodeled by the dispatcher; KV save/restore plumbing without load-aware trigger) is now closed on the code side. Six stacked commits MERGED to `epyc-orchestrator` main 2026-05-26 (merge tip `15350fe`; source branch `feat/wp-0-eval-concurrency-default` consumed + deleted post-merge; 155/155 dispatcher-adjacent tests at merge):

| Commit | WP | Status |
|---|---|---|
| `33bfe20` | WP-0 | Live — `AUTOPILOT_EVAL_CONCURRENCY` default reverted 4→1 |
| `cab27ac` | WP-1 | Live — `max_safe_concurrency(role)` topology helper; autopilot default = `max_safe_concurrency('frontdoor')` = 3 |
| `29e95b4` | WP-5 scaffold | Live — `RolePlacementPolicy` enum + accessor, conservative `solo_prefer_full` for all roles (no live behavior change) |
| `3d94a03` | WP-2 | Behind `ORCHESTRATOR_PLACEMENT_STATE_MACHINE=1` (default off) — `src/scheduling/placement.py` + dispatcher refactor with poll-on-queue |
| `b4d5161` | WP-3 | Always-on transactional `MigrationTransaction` + policy gate + `migration_budget_ms` honoring on the existing session-handover trigger. The speculative load-transition trigger was explored and removed (`_migrate_kv` cannot preempt mid-decode — rationale documented in `_dispatch` comment) |
| `66a8bfc` | WP-4 | Behind `ORCHESTRATOR_REVERSE_MIGRATION=1` (default off) — quarter→full migration with 4 guards (cooldown 2s / window 30s / per-session cap 5 / in-flight de-dup) |

Inference-gated verifications (WP-2/WP-3/WP-4 gates, WP-5 ratification, WP-6 matrix re-bench, WP-7 production rollout) are bundled in `bulk-inference-campaign.md` § Package J alongside DCP-6 and BEP-2 from the same audit batch and HLE-4 from the harness-metrics track. Priority-zero sequencing: J1 → J2 → J3 (the WP-2/WP-3/WP-4 verifications) must run BEFORE any other downstream inference Package so flag-enablement raises every subsequent Package's effective concurrency.

### Sources (2026-05-26)

- `epyc-orchestrator` branch `feat/wp-0-eval-concurrency-default` — 6 stacked WP commits, 155/155 tests green
- [`handoffs/active/eval-tower-program.md`](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign) § Package J — wires the inference gates with priority-zero sequencing
- [`handoffs/active/numa-placement-and-contention.md`](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine) — handoff frontmatter `implementation_status` block tracks per-WP status
- [`progress/2026-05/2026-05-25.md`](../progress/2026-05/2026-05-25.md) Session 14 + [`progress/2026-05/2026-05-26.md`](../progress/2026-05/2026-05-26.md) Session 15
## 2026-05-27 — Handoff hygiene now separates live serving work from stale narration

Second-pass handoff hygiene corrected an index-tracking failure: some active CPU/serving handoffs were still visible as broad work streams even though only narrow residual decisions remained. The durable serving rule is that domain indices should carry unresolved action only; completed chronology belongs in progress logs or the handoff body.

Current examples:

- `numa-prefill-decode-disaggregation.md` remains active only for the Phase 0 xGMI KV-transfer falsification gate and multi-tenant reopen condition. `inference-acceleration-index.md` and `cpu-inference-optimization-index.md` now carry explicit hygiene notes so direct readers see the pending trim.
- `wdata-aware-mul-mat-coalescing-design.md` is a completed Phase 0 negative/low-ROI analysis; keep only the decision statement and re-evaluation triggers active. Its sibling `cpu22-hybrid-spillover-design.md` should retain only a lightweight comparison pointer after trim.
- `qwen36-benchmark-fixes.md` should close or trim after one post-reboot confirmation. Qwen3.6 output and benchmark wiring are fixed; the separate bimodal-throughput regression belongs in progress/future tracking.
- `launcher-numa-mode-gating.md` is PARTIAL, not complete: the `--numa-mode {full,quarter,both}` flag landed, but the original acceptance criterion that `start --only worker_general` default to `quarter` is still unmet because default remains `both`. That default is an operator decision, not a hygiene cleanup.

### Sources (2026-05-27)

- [`handoffs/completed/handoff-backlog-hygiene-audit.md`](../handoffs/completed/handoff-backlog-hygiene-audit.md) — second-pass audit correction and outstanding domain-scoped dereferences
- [`handoffs/completed/mi210-serving-program.md`](../handoffs/completed/mi210-serving-program.md#track-numa-prefill-decode-disaggregation), [`handoffs/completed/wdata-aware-mul-mat-coalescing-design.md`](../handoffs/completed/wdata-aware-mul-mat-coalescing-design.md), [`handoffs/completed/qwen36-benchmark-fixes.md`](../handoffs/completed/qwen36-benchmark-fixes.md) — handoff notes
- [`handoffs/completed/launcher-numa-mode-gating.md`](../handoffs/completed/launcher-numa-mode-gating.md) — partial status and default-decision gate
- [`progress/2026-05/2026-05-27.md`](../progress/2026-05/2026-05-27.md) — owner-refresh and dereference queue
## 2026-05-28 — Dynamic-stack active gate clarified

The active/completed split for `dynamic-stack-concurrency.md` separates already-landed serving mechanics from still-open scheduler decisions. DS-B through DS-D remain completed evidence in the sibling ledger. The active handoff now owns DS-6/DS-7 and explicitly gates scheduler rollout on Phase E evidence; KVCOMM is optional after Attention Matching / q4_0 feasibility rather than a deployment queue item.

Operational implication: do not implement the quarter scheduler from old completed sections alone. Start from the active twin, confirm the current Phase E/autoresearch evidence, and only then decide whether DS-6 is code-ready. Sources: [`dynamic-stack-concurrency.md`](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency), [`dynamic-stack-concurrency-completed-through-2026-05-28.md`](../handoffs/completed/dynamic-stack-concurrency-completed-through-2026-05-28.md), [`progress/2026-05/2026-05-28.md`](../progress/2026-05/2026-05-28.md).
## 2026-06-26 — Prompt-construction & sampling determinism audit

A determinism audit of the live orchestrator prompt/sampling path (post-v6-iqk-cutover) established that **prompt *construction* is deterministic, but generation *sampling* was not** — and the non-determinism was masked by an accidental fallback.

**Deterministic (verified):** routing artifact `derived/stack_priors.yaml` is the source of truth (consumed via `chat_completions_roles()`, gate = `jinja ∧ enable_thinking==False`); freshness is hash-checked; no env override; template-family selection is correct per role; system prompts are static; `--jinja` is **inert on `/completion`** (the OpenAI `/v1/chat/completions` endpoint is the only one that applies the GGUF jinja template), so a role launched with `--jinja` but called on `/completion` is orchestrator-templated only — not double-templated.

**Three sampling gaps (fixed 2026-06-26):**
1. **Temperature-source split** — roles declare `generation_defaults.temperature` (0.1–0.3) but the payload builders read only `acceleration.temperature` (unset), falling back to `request.temperature=0.0`. Net effect: the whole stack ran **accidental greedy**, and the declared temps were dead config. Honoring `generation_defaults` makes sampling intentional but then requires a pinned seed.
2. **No seed** — text-gen payloads set no `seed`; reproducibility is impossible once temp>0. Fixed seed (override via `request.seed`) added.
3. **Endpoint sampler divergence** — `/completion` hard-coded `top_k/top_p/repeat_penalty`; the chat path sent none (server defaults). Two regimes for the same logical request. Unified via one `_apply_deterministic_sampling()` helper across all three payload sites (`/completion`, non-stream + stream chat).

**architect_general `enable_thinking` was inert:** its registry `enable_thinking=false` only applies on the `/v1/chat/completions`+jinja path, but the 2026-04-15 `0879ed56` `--jinja` exclusion (which guarded a confirmed Qwen3.5-122B hybrid `<think>`-loop — zero-content/4096-tok "Wait, I found a reference" cycles) routed it to `/completion`, so the kwarg never reached the server. Removing the exclusion enrolls architect into the cc-set where nothink fires (frontdoor, same family, is the working reference). **This is a revert-gate**, not a free flip — the think-loop suppression must be confirmed by the J12 probe before trusting; if it loops, revert. This updates the still-open "Spec-decode crash on Qwen3.5 hybrids" topic above: the think-loop is now mitigated via server-side nothink rather than template avoidance.

Operational implication: the stack was reproducible only by accident (temp=0 fallback). Wiring declared temps + a seed makes it deterministic *by design*, but it is a behavior change (greedy→sampled) that requires canonical-bench certification and an `autopilot_quality` instrument-era boundary.

Sources: [`prompt-construction-determinism.md`](../handoffs/active/eval-tower-program.md#track-prompt-construction-determinism) (master N14), [`bulk-inference-campaign.md`](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign) (J12 revert-gate), [`progress/2026-06/2026-06-26.md`](../progress/2026-06/2026-06-26.md).
## 2026-07-02 Update — GPU Serving Tier Arrives (MI210 installed, HIP verified)

The long-dormant GPU-acceleration workstream activated: an AMD Instinct **MI210 (gfx90a, CDNA2, 64 GB HBM2e)** is physically installed, passed into the devcontainer, and the fork's HIP build leg is verified. This turns the entire GPU-drafter design corpus from hardware-gated speculation into a live serving surface. Framing that matters for serving decisions:

**The GPU is an additive latency tier, not a replacement.** The CPU NUMA stack already runs cloud-competitive (20-50 t/s per role). The MI210's job is to lift the *hot* frontdoor + drafter path into the 100+ t/s regime while architect (Qwen3.5-122B, does not fit in 64 GB) and workers (throughput-amortized) stay CPU-resident. This is the same hierarchical "one model thinks, many work" philosophy applied across a heterogeneous CPU/GPU substrate.

**GPU discipline mirrors the CPU v6 one-kernel cutover.** llama.cpp-HIP is the single production GPU binary (native ggml-cuda + rocWMMA + MFMA, loads GGUF); vLLM is a *measurement instrument only* — it cannot serve current models because vLLM 0.10.1 and even v0.22.0 lack the `gemma4`/`qwen35` architectures, so a shared Qwen3-8B is used for any head-to-head. First-pass observations (contended host, not decision-gating): fp16 per-stream llama.cpp-HIP 62.45 t/s vs vLLM ~69 t/s (+11%); batched 32-way 909.8 vs 1129 gen tok/s (+24%). vLLM's edge is batched serving; llama.cpp already reaches 62% of the HBM roofline at fp16, so the earlier ~33-47% ceiling at Q4_K/Q8_0 is a quantized-dequant artifact, not general kernel immaturity.

**Two serving-relevant unblocks.** (1) GPU-side MTP spec-dec works: gemma-4-31B + its NEXTN head both on ROCm0 → 43.25 t/s (1.44x, 59.7% accept), the first live evidence for the head-on-GPU / trunk split. (2) qwen35 (gated-delta-net) decodes clean on the GPU HIP path, localizing the persistent CPU spec-dec crashes (M-RoPE/GDN `GGML_ASSERT(logits != nullptr)`) to the CPU speculative codepath rather than the qwen35 forward pass. Neither supplies the N5 frontdoor-drafter acceptance-rate (α) number, which remains the single gating measurement for all GPU placements. The gfx90a support matrix is settled on paper: Triton/FlashAttention-2/vLLM-core cover the card; AITER/MORI/DeepEP are CDNA3-only; Vulkan is impossible on CDNA2 — HIP/ROCm is the only path.

Sources: [gpu-drafter-mi200-investigation.md § 2026-07-02 Advancement](../handoffs/archived/gpu-drafter-mi200-investigation.md), [gpu-acceleration-path.md](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path), [2026-07-02 ROCm MI210 vLLM / gfx90a deep-dive](../research/deep-dives/2026-07-02-rocm-mi210-vllm-gfx90a.md), [moe-spec-cpu-spec-dec-integration.md](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration).
## 2026-07-05 Update — Launcher NUMA Default Flip, DS-7 Profile Codified, Restart-Applicator Hardening, MoE-on-GPU Deployment Wins

Five serving-plane threads advanced this window: the launcher now defaults to a single NUMA mode (no more silent full+quarter oversubscription), the dynamic-stack effort resolved its Phase E profile decision without touching the live stack, the capability-registry restart applicator gained strict-scope gates, the standardized stack-change pipeline caught and repaired source-fingerprint drift twice, and the MI210 campaign produced measured (observation-grade) config wins for MoE-on-GPU aggregate serving.

### Launcher `--numa-mode` default flipped to `quarter` (full XOR quarters, resolved)

The long-standing launcher hazard — `orchestrator_stack.py start --only worker_general` silently bringing up **all 5 instances** (1 full-NUMA 96-thread + 4 NUMA-quarter 48-thread), whose CPU sets overlap → ~1.5× oversubscription — is now closed. Orchestrator `01d14301` makes both the CLI parser and the programmatic `cmd_start()` fallback default `--numa-mode` to `quarter` instead of `both`. The overlap was not cosmetic: the 2026-05-08 discovery measured load average jumping to 420 and the full instance collapsing from 76.5 t/s solo → 9 t/s once the quarters ran alongside it. gemma4's `-t 96` per-instance made the collapse visible where the pre-2026-05-08 Qwen3-Coder worker's lighter `-t 24` had masked it.

- `--numa-mode full` starts only the full-NUMA instance (max single-request throughput); `quarter` starts the 4 quarters (max aggregate throughput under multi-request load); `both` remains available as compatibility mode and still emits the oversubscription advisory.
- Filtering lives in `stack_manifest.py:_filter_by_numa_mode`, wired at `stack_commands.py:393`; the flag is declared at `orchestrator_stack.py:1324`.
- The default flip is a launcher-source change, so it also rippled through the stack-change pipeline as a source-fingerprint repair (below). Handoff `launcher-numa-mode-gating.md` is now COMPLETE.

### DS-7 static-prewarm profile decision (DS-6 QuarterScheduler parked)

Dynamic-Stack Phase E closed its interpretation step **without a live stack change**. The DS-E1 evidence packet (`dynamic_stack_evidence_packet.py`, output `orchestration/reports/ds_e1_evidence_packet_20260705T094913Z.{json,md}`) reports `ready_for_profile_decision=true`: generated stack-prior roster ready (10 live roles, compiled 2026-07-05), DS-5 research-manifest freshness ready, contention matrix ready, RI-10 canary evidence ready, and production KV-size measurements ready. Two freshness subtleties were codified so auxiliary topology no longer creates false DS-E1 blockers:

- **Content-aware manifest freshness** (`c98c9e14`): same-version stack-prior recompile timestamp drift is accepted as long as every live role is still covered (`stack_priors_version=4` matches).
- **Measured-subset contention validation** (`a62f9d14`): the contention matrix is validated against its measured contention-role topology (`df373c79cc4af06f`), excluding launcher-only auxiliary `eval_batch_frontdoor`; the full live topology hash `5d19b3e4edf6fc27` differs only because it includes that auxiliary.

Decision (`ds7_profile_decision_20260704T194020Z.{json,md}`): retain `stack_templates/default.yaml` as `steady_state_static_prewarm` (`metadata.ds7_profile`, `metadata.ds7_decision.status=retain_default`); `load_template()` now preserves template metadata so the decision is machine-readable. `orchestrator_stack.py start --stack-profile default --validate-only` passed with **17 roles, 28 instances, 657 GB RAM estimate**. DS-6 QuarterScheduler stays parked — implement dynamic quarter reassignment only if future DS-E1-equivalent evidence shows static pre-warm leaves material throughput/latency on the table. Note the `data/kv_cache_quant/kv_quant_*.csv` artifacts are explicitly **not** DS-E1 evidence (different schema/contexts, no production role rows) and must not be converted into the gate. Phase F KVCOMM remains a separate research fork that must not block DS-6/DS-7.

### Capability-registry W3 safe role-restart applicator — strict-scope hardening

The dormant `config_applicator.restart_role()` primitive (never wired into live AutoPilot) gained strict opt-in gates for future promoted callers (`7b47671e` lineage, hardened 2026-07-04):

- `require_explicit_affected_roles=True` fails **before** dispatch pause, registry edits, or reload unless the caller supplies the exact affected-role surface — a "role restart" can bounce sibling roles because same-GGUF roles share one server process (`feedback_same_model_roles_share_server`), so restart scope must be declared, not inferred from stack-prior topology.
- `require_smoke_check=True` fails **before** reload unless a role smoke hook (canned completion) is present.
- The registry validator now rejects any `role_restart` / `stack_restart` row missing `smoke_check: canned_completion` and `require_explicit_affected_roles: true`, on top of the earlier structured `trial_protocol` contract (`class: batched_restart`, `min_trials >= 1`, `restore_after_batch: true`, non-empty `boundary_event`). First restart-class rows (`moe_spec_budget`, `ea_compaction_profiles`, `draft_max_p_split`) carry the shared 5-trial-restore / `role_restart_boundary` contract.

W3 remains open only for a **shadowed live restart attestation**, itself gated on `evidence-plane-ledger.md` Phase 1 (the instrument must certify effects before the optimizer gets restart-class levers). No capability row was promoted; no live restart was enabled. W0 workload-class tagging is fully closed (live `ChatRequest.workload_class` constrained to `interactive|eval_batch|campaign`; unset requests infer `eval_batch` for background/batched calls without changing admission priority). W2 compilation (generated Action-Availability + master-index A-by table) is adopted with drift guards.

### Standardized stack-change pipeline — twice caught source-fingerprint drift

The canonical gate (`stack_change_pipeline.py check --run-promotion-gate`) continues to work as designed: it catches stale generated metadata after any launcher/registry source change and forces regeneration through the canonical `update` path.

- **2026-07-04**: `stack_change_guard.py --all-hardcoded-surfaces` caught stale generated stack-prior `source_artifacts` metadata for `orchestrator_stack.py`; regeneration refreshed descriptors, stack priors, procedure enums, and the operator summary with **no semantic role diffs**; promotion gate passed 181 tests.
- **2026-07-05**: after `01d14301` changed the launcher NUMA default, the guard again caught stale `source_artifacts` for `orchestrator_stack.py`; Orchestrator `a0377110` regenerated through the canonical pipeline. GitNexus impact was HIGH for `compile_stack_priors` (60 upstream), MEDIUM for `write_stack_priors` (49), LOW for `run_stack_change_pipeline` (2), but the diff was **metadata-only**: compiled timestamps, source commits, source hashes, and summary fingerprints — no role rows, ports, tiers, launch requirements, or procedure enums changed. `check --run-promotion-gate` returned `summary: ok` with `guard_all_surfaces/guard_strict/runtime_attestation: ok` and 181 tests passing.

Guard inventory holds at `consumer_surface_count=13`, `rule_count=27`, `exceptions: []`. Remaining pipeline work is opportunistic high-risk consumer migration and W4 swap-CI expansion, both on-new-finding rather than an already-identified open gap.

### MoE-on-GPU aggregate deployment wins (measured, production-hold)

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review. All MI210 numbers below are OBSERVATION (no P-GPU-1 protocol); they gate nothing until certified through MEASUREMENT.md, and the operator placed an explicit **production hold** (2026-07-04) — nothing deploys, all changes stay experimental, and any prod push additionally requires CPU-numerical-correctness verification (untestable while the CPU stack serves production).

From the 2026-07-04 MI210 campaign on gemma-4-26B-A4B (the clean MoE-no-GDN test vehicle), two zero-code role→config wins for a MoE role hosted on the GPU (the findings-02 residency bet — **not** a change to the current CPU stack):

- **Win 1 — `-fa 1` for aggregate decode (B≥8).** Flash-attention is a WIN at batch for MoE-on-GPU — the *opposite* of the dense-hybrid Qwen3.6-27B, where gfx90a FA is prefill-only and `-fa 1` hurt everywhere. Measured S_TG t/s: at B=1 `-fa 1` costs 7–12% (Q8 96.2→85.0, bf16 72.6→67.4), but crosses over near B=8 and dominates at scale — B=128 Q8 851→1107 (+30%), bf16 1083→**1548** (+43%). FA fuses the KV mat-vec and avoids the V-cache padding that `-fa 0` forces on gemma's uneven-V-size layers. **Rule: `-fa 1` for aggregate serving (B≥8); `-fa 0` for single-stream latency.**
- **Win 2 — bf16-for-aggregate / Q8-for-single-stream.** Crossover ≈ B=16–24: Q8 wins low-batch (+27–37% at ≤B8), bf16 wins high-concurrency (+27–43% at ≥B32) because high-batch GEMM is compute-bound and bf16 runs native on CDNA2 matrix cores with no dequant tax (B1→B128 scaling: Q8 8.85× vs bf16 14.9×). HBM-fit-gated: bf16-26B @B128 / 32k-ctx = 56.6 GB of 65.5 (fits, ~9 GB headroom); a larger MoE would not fit at B128 on the 64 GB card.
- **Combined peak: bf16 + `-fa 1` @ B=128 = 1548 t/s** aggregate — ~2.75× the prior Q8 `-fa0` @B32 anchor (563), entirely config, zero kernel work.
- **Not levers (measured, do not attempt):** the L1-MoE `mmid` dispatch threshold (forcing experts to MMQ at low batch is net-negative — B2 −30%, B4 −21%; MMVQ is the correct low-batch kernel and the default threshold 8 is already optimal); and **MTP for MoE-on-GPU decode** (−12%, head-quant-independent — verify overhead on already-fast plain MoE decode; the MTP verdict itself is owned by the speculative-decoding page).
- **Still open (our-side kernel bet):** the real aggregate ceiling is Q8-MMQ GEMM efficiency (61% of B=32 decode; 2.61 vs bf16 3.22 waves/CU occupancy) — a fused-dequant Q8-MMQ kernel could make Q8 aggregate-competitive at half the HBM, but that is a research bet (L3-MoE), not low-hanging. Until then bf16 is the aggregate precision.

Meta-finding reinforced across the campaign: every lever's sign is a function of arch × substrate × batch — never carry a verdict across dense↔MoE or GPU↔CPU.

Sources: [launcher-numa-mode-gating.md](../handoffs/completed/launcher-numa-mode-gating.md), [dynamic-stack-concurrency.md](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency), [capability-registry-and-promotion.md](../handoffs/active/stack-lifecycle-program.md#track-capability-registry-and-promotion), [standardized-stack-update-pipeline-finalization.md](../handoffs/active/stack-lifecycle-program.md#track-standardized-stack-update-pipeline-finalization), [moe-aggregate-deployment-wins-brief.md](../handoffs/completed/moe-aggregate-deployment-wins-brief.md), [progress/2026-07/2026-07-04.md](../progress/2026-07/2026-07-04.md), [progress/2026-07/2026-07-05.md](../progress/2026-07/2026-07-05.md).
## Realized-fleet truth (ESC-8, compiled 2026-07-22)

Production routed correctly only by accident for two days: a poisoned `STACK_NUMA_MODE=full`
env + a valid full-mode runtime-facts manifest were held off by a silently-swallowed circular
import (`handoffs/completed/esc8-stack-restart-landmine-audit-2026-07-22.md`). The durable rule
extracted into code: **no layer may trust launch-time intent over the realized fleet**.
`scripts/server/realized_fleet.py` (TCP-probe mode classification, injectable) now backs the
facts writer (realized-state serialization, unknown≠"full"), launch-time env alignment, config
lineup liveness validation, the priors compiler (refuses ambient default-full), the stack-change
guard, and the dashboard. The manifest is honest for the first time (realized mode + 21 live
servers), verified end-to-end. Deploy discipline: SIGSTOP the eval runner before any API reload
(no client reconnect backoff — two burned-arm incidents), and implementation subagents carry
zero process-management authority (a prose ban failed; 532 questions paid for the lesson).
## Cold-fleet mode inference in the stack-change gate (2026-07-25)

**Why a cold start cannot be gate-green, and why that is correct.**

The stack-change guard builds its launch view by resolving NUMA mode as
*realized-fleet → `ORCHESTRATOR_STACK_NUMA_MODE` → default `full`*. On a fully-cold host
there is no realized signal and a clean shell has no env, so the view is built for `full`
while the registry documents the live lineup — producing wholesale mismatch errors (37 in the
2026-07-25 instance; the same family as an earlier 105-error class for live fleets). A CLI
`--numa-mode` flag existed but was **never consulted by the guard**; it is now threaded into
the gate subprocess env (precedence unchanged: realized > CLI > env > default), which took
that instance from 37 errors to 1.

**The residual 1 is by design, and the distinction is subtle enough to be worth recording.**
`_check_stack_priors` sets `require_realized_mode=True` **not** for write-safety but for
*comparison validity* — so a clean-shell check computes the same lineup an update would write
and cannot report quarters-only priors as "stale" against a full expected. Kill-chain-A4
write protection lives only on the *update* path. The refusal is the fail-closed alternative
to a comparison the tool cannot trust.

**Do not "fix" this by trusting an explicit mode on a dead fleet.** That carve-out is
explicitly encoded as prohibited in `tests/unit/test_stack_priors_compiler.py`:
*"An explicit env does NOT rescue a no-signal probe (unverifiable fleet)."* Changing it means
changing a test that is the specification, with the owning surface's sign-off.

**Consequence**: the documented cold-start recipe (dry-run to verify the priors refusal is the
*only* residual, bring up with the gate skipped, then run the pipeline update immediately once
the fleet is realized and the mode is derivable) is the **sanctioned** path, not a workaround.

_Sources: `handoffs/completed/esc8-stack-restart-landmine-audit-2026-07-22.md` § 2026-07-25;
`epyc-orchestrator ed6288ea`._
## Compiling the stack: the derived layer is the only thing production reads (2026-07-31)

Confidence: `verified` — every claim below was checked against the live process table
(`/proc/<pid>/cmdline`), the compiled artifacts on disk, or an executed pipeline run, not
against config or intent.

**The load-bearing fact: the master registry is not what launches anything.** Production
serves from `orchestration/derived/stack_priors.yaml`, which is compiled. Three separate
correct edits to master — a spec-recipe reversal made on falsification evidence, four
throughput-prior corrections, and the NUMA topology cutover — all landed in master and **none
reached the launcher**, because the step that would carry them was silently skipped for days.

### The fail-quiet that caused it

`scripts/registry/stack_change_pipeline.py update` regenerated descriptors and priors **from
the lean registry**, and nothing in it recompiled lean from master. Run alone it printed
`descriptors: updated / stack_priors: updated / guard: ok` while re-emitting the stale values
verbatim: a green result computed over the wrong input. The blast radius was not academic —
production was one `start` away from launching a composed `ngram-mod,draft-mtp` recipe that had
already been falsified and reversed in master, where `ngram-mod` alone costs 23–31%.

**Generalization worth carrying**: a pipeline that verifies *the artifact it wrote* rather than
*the artifact its consumer reads* cannot detect a stale input. This is the same class as the
seven fail-open guards catalogued in [`formal-verification`](formal-verification.md); this one
just had production reach.

### Compile is now a pure function of its declared inputs

`compile(master, role assignments, topology) -> lean -> derived`. Three deviations were closed:

1. **`registry_compiler --force` is now the pipeline's first step**, in both `check` and
   `update` — the missing hop, no longer something a human must remember.
2. **Topology is declared, not probed.** It previously came from a probe of the *running*
   fleet, so identical inputs produced different artifacts depending on machine state. It now
   lives in `orchestration/stack_topology.yaml` and the live probe is a **backstop**, not the
   decision-maker. This directly retires the cold-start pathology recorded in the 2026-07-25
   section above: the compile no longer needs a realized fleet to know what to build.
3. **One mode resolver.** `check` and `update` resolved NUMA mode separately and could
   disagree; there is now a single resolver that reports its source.

Verified both directions: clean shell → `acceptance: no-inference checks passed` (the first
fully-green clean-shell run; it was **39 errors** the same morning), and master mutated by one
comment → `lean_registry: stale`, exit 1. A false positive was caught before shipping — the
pipeline's active-role set carries `eval_batch_frontdoor`, which the lean projection does not,
so the cache key never matched and the step reported stale on every run.

### Binaries resolve by backend, so a role's kernel follows its declared device

Four kernels, three ggml generations (llama.cpp 0.16.0, whisper.cpp 0.18.0, qwentts.cpp
0.17.0). A stable layer at `/mnt/raid0/llm/kernels/production/{cpu,gpu,stt,tts}` plus
`src/registry/kernel_paths.py` resolves them and **raises** on an unresolvable backend rather
than falling back. `_backend_for_role()` maps device `ROCm*`/`cuda*`/`gpu*` → gpu, else cpu;
`stack_priors` emits a per-role `binary_path` and the launcher verifies live matches declared.

**Why this was urgent rather than tidy**: `llama.cpp/build/bin` has **no `libggml-hip.so`** —
it is a CPU-only build. Before this change no registry field named a binary path and the
launcher used `build/bin` unconditionally, so a registry edit moving a role to the GPU would
have launched it on the CPU binary **silently**, because a missing HIP backend does not error.
Four roles were queued for exactly that move.

A near-miss inside the same change is instructive: `env_policy`/`kmp_blocktime` key off
`binary_dir` being *truthy*, so always-populating it would have flipped every role from
`canonical` to `binary_override_strip_ggml` with `KMP_BLOCKTIME=10`. **Deriving a value that
was previously a sentinel changes the meaning of every check that tested it for presence.**
Explicit override and derived default are now distinguished and the env policy is asserted
unchanged.

### Kernel freeze scope is a projection, not a list

The question a freeze must answer is narrow: *which models must show no regression before this
kernel may serve?* A curated list goes stale the moment a role is repointed, and a stale gate
is worse than none because it passes while testing the wrong thing. The correct set is derived:
**the models that matter for backend B are exactly the models whose roles resolve to B in the
compiled priors** (`scripts/validate/kernel_freeze_scope.py`).

**This is what makes the four kernels independently upgradable.** A whisper.cpp upgrade cannot
regress a role that never calls whisper.cpp, so it is not gated on one. At the 2026-07-31
snapshot: `cpu` serves 10 roles across **5 distinct models** (bench the *models*, not the roles
— several roles share one server); `gpu`, `stt` and `tts` serve none, so a freeze for those
gates on nothing from the stack and needs only its own functional evidence.

Promotion is a symlink move and rollback is repointing to the archived target — **neither
registry changes, and no launcher changes**. The binary name is deliberately unchanged, which
is what lets the orchestration apparatus keep working untouched. Changing *which* backend a
role uses is a topology change, not a kernel freeze, and gates on the stack-change pipeline
instead.

### Two operational residues

- **Byte-hash pins on source files do their job and must be refreshed as part of the edit.**
  The priors pin `orchestrator_stack.py`'s SHA-256; adding one function staled the artifact
  immediately. That is correct behaviour, not friction.
- **The stack-change gate cannot distinguish "aux service unmanaged" from "unsafe to launch".**
  It refused a launch on `runtime_attestation: live process drift` for two long-running
  services (`:8000` orchestrator API, `:9000` faster-whisper) while every config gate was
  green, and the only available response was `ORCHESTRATOR_SKIP_STACK_CHANGE_GATE=1`. A gate
  whose sole failure response is a blanket bypass trains the bypass. Bringing those services
  under management is tracked as W4/W5.

_Sources: `handoffs/active/numa-placement-and-contention.md` § SESSION APPEND
2026-07-31 (20:00–21:00Z), ADDENDUM, ADDENDUM 2, ADDENDUM 3;
`docs/reference/kernel-freeze-runbook.md`;
`artifacts/audit/orchestration-wiring-audit-20260731.md` (epyc-root `5d4d05a6`);
`progress/2026-07/2026-07-31.md` § Session 20:00–23:00Z;
`epyc-orchestrator` `ed891211`, `596e2189`, `c1a004bf`, `b060dd56`, `4e8bf1f0`, `ca5f3e81`._
## Compiled Update — 2026-08-11 production v9 stack restoration

The complete serving stack is resident again on frozen production v9. Runtime attestation matches
`production-consolidated-v9` at `0db32c06e3e550065b78311a6031ef3dd2c4f27c` (binary 10125), all
six backend groups and probes report healthy, the embedders warmed, speech launchers proved their
tree-local ggml linkage, and a live TTS synthesis smoke passed. This is a stack-health result, not a
new model-quality or throughput claim.

The first cold start failed closed because `stack_paths` imported the full config graph before
publishing the binary/path constants that the config graph itself imports. Runtime-facts NUMA
inference then failed and selected an inactive manifest. Orchestrator `74c68a2a` breaks that cycle
without removing `PathsConfig` environment overrides; `969244d8` regenerates the stack derivatives
from the repaired loader. Focused config/manifest tests passed 142/142 and the complete launch gate
passed 191/191. The reusable lesson is that launcher leaf modules must publish path constants before
importing configuration consumers: generated topology selection is only as reliable as the import
graph that feeds it.

### Source References (2026-08-11)

- [`progress/2026-08/2026-08-11.md`](../progress/2026-08/2026-08-11.md) — live restoration, health probes, root cause and verification counts.
- [`ratify_v9_final_freeze_20260811.json`](../artifacts/operator/ratify_v9_final_freeze_20260811.json) — ratified kernel identity and rollback boundary.
- [`v9-kernel-promotion-attestation.json`](../handoffs/active/v9-kernel-promotion-attestation.json) — frozen CPU/HIP and production certification evidence map.
- [orchestrator `74c68a2a`](https://github.com/pestopoppa/epyc-orchestrator/commit/74c68a2a8e01a0f4a8c93a49fa32c0b85494f501) and [`969244d8`](https://github.com/pestopoppa/epyc-orchestrator/commit/969244d8015155c0193ad2780313a858df3f0ba1) — circular-import repair and regenerated derivatives.

## Three ggml generations in one fleet: why `prepend` is right for llama and wrong for speech (2026-08-12)

The production kernel set runs **three different ggml generations** — llama.cpp (v9), whisper.cpp
(0.18.0, STT) and qwentts.cpp (0.17.0, TTS). A binary that inherits another tree's ggml runs silently
wrong, so `scripts/server/stack_env.py` composes `LD_LIBRARY_PATH` in **two modes**, and the choice
between them is not stylistic:

- **`prepend`** — declared paths lead, the ambient value is kept behind them. Correct for **every
  llama-server role**, because the ambient path *is* the CPU llama tree and is a legitimate fallback.
  The loader takes the first directory containing a matching soname, so the GPU tree wins for every
  library it actually ships — and `build-hip/bin` ships all four, including `libggml-hip.so.0`.
- **`replace`** — declared paths are the *whole* value. Required for any binary from a tree with its
  own ggml generation. `stack_manifest.py:318` defaults to `replace` whenever a service declares
  `backend:`, and speech paths are **backend-derived** (`backend_ld_library_path`), not read from the
  manifest's `ld_library_path` (which is empty for both speech services).

**Why prepending cannot rescue a speech kernel.** Prepending llama's tree in front of whisper's does
not produce a clean failure — it produces a **mixed load**: `libggml`, `libggml-cpu` and `libggml-base`
resolve from llama's 0.16.0 while `libggml-hip` resolves from whisper's 0.18.0, because llama's tree
ships the first three and not the fourth. Two ABI generations in one process. The mixed outcome is worse
than a clean failure precisely because it starts and produces numbers.

**Verifying this is itself a trap — measure the launcher's environment, not your shell.** Two distinct
false findings came from getting this wrong on 2026-08-12:

1. Running `ldd` in an **agent shell** shows llama's GPU binary resolving CPU ggml, which reads as a P1
   "production runs on CPU". It is an artifact: the shell has only the ambient path; the launcher
   prepends `build-hip/bin`. The falsifier was throughput — ~50 t/s on a 27B is impossible on CPU.
2. Calling `build_service_env()` on the **raw manifest spec** reports `paths=[]` for whisper and tts,
   which reads as "replace mode declared but never applied". Also an artifact: it skips the
   backend-resolution step the launcher runs first.

`verify_speech_kernels.sh` encodes the distinction properly — it runs **two** checks, a *launch-recipe*
check (is the frozen tree self-sufficient?) and an *ambient* check (is this shell poisoned?). Both are
RC=1, and they answer different questions. A launch-recipe pass with an ambient fail means production is
fine and hand-run measurement is not.

**Committed is not deployed.** The ambient poisoning had a correct fix committed on 2026-07-31
(`136894e8`, dropping CPU-only llama dirs from the global `LD_LIBRARY_PATH`; both `/etc/environment` and
`.devcontainer/devcontainer.json` carry the clean value). It was still not live on 2026-08-12: container
PID 1 started 2026-07-29, two days *before* the fix, and a `containerEnv` change only takes effect on
rebuild. Reading a committed file and concluding a running process has the fix is the general trap —
check the process, not the repo.

**Source references**
- `scripts/server/stack_env.py` — `compose_ld_library_path`, `build_service_env`, and the mode contract
- `scripts/server/stack_manifest.py:318` — `replace` default when `backend:` is declared
- `scripts/server/orchestrator_stack.py:2337-2344,2479` — backend resolution and `verify_ggml_linkage`
- `scripts/session/verify_speech_kernels.sh` — the two-check design and INC-20260731 rationale
- `progress/2026-08/2026-08-12.md` — the two false findings and their retraction

## Compiled Update — 2026-08-21: a registry swap is not served until the DERIVED layer recompiles

The Qwen3.6→Qwen3.8 rollout produced a three-layer lesson that extends the standing
"pipeline-green ≠ starts ≠ live==config" rule with a fourth inequality: **master-swapped ≠
lean-compiled ≠ derived-compiled ≠ served.** The master registry was swapped and validated on
2026-08-20 (`b376dadd`), and the lean runtime view auto-recompiles at `orchestrator_stack.py start`
— but the DERIVED artifacts (descriptors, stack_priors) had been compiled 2026-08-11, nine days
pre-swap, and the launcher reads them AS-IS with no recompile at start (`orchestrator_stack.py:252-262`).
A stack start in that state would have served the OLD model at the OLD draft depth while every
config a reader would check said otherwise. The ratification that closed it
(`ratify_qwen38_registry_swap_20260821.sh`, executed; orchestrator `7483d7fb`) recompiled the chain
and verified the derived layer names `Qwen3.8-27B-Q8_0` @ `draft_max 8`.

Two adjacent facts worth keeping with it:
- **A `NOT_SELECTABLE` challenger compiles into the lean but not the launch layer** — decision
  context carries through (`challenger_under_evaluation` at lean line ~2511), launch requirements
  do not speculate. That asymmetry is correct and deliberate; a recompile that strips the
  challenger from the lean, or promotes it into launch, is a defect.
- **`guard_all_surfaces` carries pre-existing quarter-port drift** (frontdoor/worker/ingest
  `serving.ports` vs launch manifest, unchanged since 2026-03, 13 errors) — filed as Q38-T4 in
  [`qwen38-27b-replace-qwen36.md`](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36). It blocks a
  fully-green check without blocking swap surfaces, i.e. a red guard is not necessarily YOUR red.

### Source References

- [`qwen38-27b-replace-qwen36.md`](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — the swap, ratification v2 rationale, Q38-T4
- `scripts/operator/ratify_qwen38_registry_swap_20260821.sh` — the phased recompile + its header's corrected audit trail
- epyc-inference-research `b376dadd` (master swap), orchestrator `7483d7fb` (executed ratification) — direct commit reads
- [`progress/2026-08/2026-08-21-operator.md`](../progress/2026-08/2026-08-21-operator.md) — the coordination record

## Compiled Update — 2026-08-21 (evening): a stack-change guard must be checked under the PRODUCTION fleet mode

Q38-T4 closed with neither proposed fix being right: the 13 registry-vs-stack "drift" errors were a
**check-time mode artifact**. The guard builds its launch view against the *realized* fleet mode and
defaults to `full` in a clean shell (`stack_change_guard.py:1183-1191`), which filters the half
instances out of its view while the master unconditionally projects them into `serving.ports`. Under
the production mode (`ORCHESTRATOR_STACK_NUMA_MODE=both`) all 13 errors vanish with **zero data
edits**, and after a mode-correct `update` the campaign's first fully green stack-change check landed
(`guard: ok`, `guard_strict: ok`, acceptance passed). Master, topology, template and manifest were
correct all along. **Rule: run every stack-change check under the exported production fleet mode —
a guard evaluated in a default shell is checking a fleet that does not exist** (the same
near-miss class as the 08-21 numa_ports/stack-template lesson). The ratify script now exports the
mode. Same day: the Qwen3.8-27B registry swap completed end-to-end (master registry `b376dadd`,
compile chain via `ratify_qwen38_registry_swap_20260821.sh` v2, derived `stack_priors.yaml` verified
serving Q38 @ draft_max 8), and the CT-1 chat-template A/B launched with its belief-kernel write-side
hook filed before the first result (SC46). Remaining on operator sequence: Q38-T5 stack start +
`live == config` checklist.

### Source References

- [`handoffs/completed/mi210-serving-program.md`](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — Q38-T4 ✅ closure with the mode-artifact diagnosis
- [`handoffs/active/harness-program.md`](../handoffs/active/harness-program.md#track-qwen-chat-template-evaluation) — CT-1 A/B launch + SC46 wiring
- [`progress/2026-08/2026-08-21-operator.md`](../progress/2026-08/2026-08-21-operator.md), [`progress/2026-08/2026-08-21-research-intake.md`](../progress/2026-08/2026-08-21-research-intake.md)
## Compiled Update — 2026-08-22: the KV-migration path is live, but its "VERIFIED" state proves transport, not reuse — and on the hybrid frontdoor only strict continuations reuse a restored cache

Sources: `handoffs/active/numa-placement-and-contention.md` (Stage-2b research-intake riders
intake-1274, intake-1279#record, dived 2026-08-22; earlyoom residual audit 2026-07-29; DS-7-guard row).
The three-arm reuse measurement and the multi-turn replay these findings gate are OPEN — what is
compiled here is the code-verified failure surface, the live-path evidence, and the corrected
scope, not their results.

- **The frontdoor slot save/restore path is LIVE, not dormant — its dormancy escape clause is
  void.** `--slot-save-path /mnt/raid0/llm/cache/kv_slots/frontdoor` is set on all three frontdoor
  instances (8070/8080/8180, read from `/proc/<pid>/cmdline`); 75 `kv_migrate_*` artifacts sit on
  disk; live probes recorded forward=6 / reverse=4 with `n_aborted=0`. Qualification: the newest
  artifact is 2026-08-09 and all carry synthetic `old-sess_*` ids, so the path is proven wired,
  enabled and executed — exercise by *production traffic* in the last two weeks is unproven.
- **`MigrationState.VERIFIED` verifies transport, not reuse.** `concurrency_aware.py:679` advances
  to VERIFIED with `detail="restore_confirmed"` on an HTTP 200, and `:682` then erases the source
  slot. `n_restored` proves the file loaded, not that a single token will be reused: a zero-reuse
  migration would advance to VERIFIED, destroy the source, and record success. The true reuse
  instrument already exists — `n_prompt_tokens_cache` via `GET /slots`, or `timings.cache_n` on
  the first post-restore completion ([benchmark-methodology.md](benchmark-methodology.md) already
  names it as the correct KV-reuse counter). **Reconciliation with the 2026-07-21 ROUTE-A3 closure
  above**: the forward=6 / reverse=4, `n_aborted=0` probe ratified the migration *transport* under
  traffic; by this state-machine reading it did not — and structurally could not — assert any
  reused token. The fix (gate the source erase on a reuse assertion, or rename the state) is filed
  but not landed.
- **Hybrid restore reuse is all-or-nothing on prompt shape: strict continuation reuses fully;
  divergence or exact repeat reuses zero.** Upstream #25913's "restore silently delivers zero
  prompt reuse on hybrid/recurrent models" was scope-corrected by the 2026-08-22 dive against our
  own frozen v9 source: `server-context.cpp:3320,3322` compute
  `pos_min_thold = max(0, pos_next - n_swa - (has_new_tokens ? 0 : 1))` and the reset block at
  `:3374` runs only when `pos_min >= pos_min_thold`, while `llama-memory-hybrid.cpp:172-175`
  returns the *recurrent cell's* position as `seq_pos_min` — stated outright by the PR author and
  matched by four independent upstream measurements. The frontdoor model (`qwen35moe`, 30 Gated
  DeltaNet + 10 full-attention layers) is squarely hybrid-recurrent, but our full↔quarter
  migration is a turn-boundary session handover — the *continuation* shape. So "every migration
  costs a full re-prefill" is NOT the default expectation; it is the failure mode that occurs when
  something rewrites the restored prefix (a rendered chat-template byte change, reasoning-block
  stripping — mitigated today by `--reasoning off` — or any injected timestamp/preamble). The open
  gate is correspondingly cheaper: determine whether our request stream stays a byte-exact strict
  continuation across a migration boundary, not confirm a known loss.
- **Restore-measurement methodology hazard: leftover in-RAM checkpoints fake restore success.**
  The fixture for any restore-reuse measurement must restart the target server (or set
  `--cache-ram 0`) between arms — an upstream reporter lost a day to resident checkpoints making a
  broken restore look like a 340× success, and the frontdoor runs the 8 GiB `--cache-ram` default
  with no override.
- **#25592 is the wider hybrid exposure, and it is absent from v9.** It fixes the *live in-memory*
  checkpoint path for hybrid/recurrent models — exercised on **every request**, not only on
  migrations. Our frozen tree still carries the unfixed `[TAG_CHECKPOINTS_FIX_POS_MIN]` TODO
  verbatim (`server-context.cpp:2332-2337`), and its four independent upstream verifications
  include Qwen3.6-35B-A3B — the exact frontdoor model. The whole adjacent checkpoint cluster
  (#24055, #25472 merged, #25592 open, #26004) is **performance-only** — lost reuse and forced
  full re-prefill, never wrong output. If the open multi-turn replay shows a non-trivial forced
  re-prefill rate, #25592 is a v10 candidate ahead of #26004.
- **The frontdoor's `-ub 8192` is silently inert.** `cparams.n_ubatch = std::min(cparams.n_batch,
  n_ubatch)` and `-b` is never passed, so the effective micro-batch is the **2048 default**. The
  launch config misrepresents itself, and any reasoning that assumed an 8192 ubatch on the
  frontdoor is wrong. Fix (pass `-b 8192` or drop the flag) is filed, not landed — independent of
  everything above.
- **earlyoom residual, re-verified 2026-07-29 (auditor): the tweak is host-side operator-only, and
  the measured risk is a futile kill, not "agents are victims".** Premise confirmed — the live
  process (`-M 41943040,20971520 -s 100,100 -r 60 --sort-by-rss --ignore
  '^(llama-server|sd-server)$' --prefer '^llama-bench$'`) does not ignore `claude|codex`. But the
  original prescription cannot be followed from any agent session and **both of its steps point at
  things that do not exist**: `/etc/default/earlyoom` is absent and the container is not
  systemd-booted — earlyoom is PPID 1, started at host boot, outside the container entirely. This
  refines the 2026-06-05 earlyoom entry above: the durable in-container protection remains
  launcher-side `oom_score_adj`; the ignore-regex edit is a HOST action. Measured sharpening of
  the rationale: thresholds are ~40 GB warn / ~20 GB kill against 1133 GB total with the memory
  held by *ignored* llama-servers, so if earlyoom ever fires, `--sort-by-rss` selects a ~0.7 GB
  agent session against a ~20 GB deficit — destroying a main without relieving pressure.
- **The DS-7 default template is now self-policing against generated live priors** (orchestrator
  `464aca54`, 2026-07-06 — completes the DS-7 record in the 2026-07-05 update above):
  `validate_template()` fails the production `default` profile if deployable role ports drift from
  generated live stack-prior serving ports, and alias roles pass only when their generated serving
  ports are covered by the alias target. Experimental templates stay flexible and embedding-only
  helper roles remain outside the parity surface.

### Source References

- [dynamic-stack-concurrency.md](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency) — sole compiled
  source: Stage-2b intake-1274 and intake-1279#record riders (restore semantics, VERIFIED misnomer, `-ub` inertness,
  #25592 exposure, fixture hazard), the 2026-07-29 earlyoom audit, the DS-7-guard row.
- [benchmark-methodology.md](benchmark-methodology.md) — already documents `timings.cache_n` /
  `n_prompt_tokens_cache` as the true KV-reuse counter; the instrument the VERIFIED state should
  consume (cited by the source at its line 257).
- [earlyoom-oom-protection.md](../handoffs/completed/earlyoom-oom-protection.md) — the deployment
  closure whose optional `--ignore` residual the 2026-07-29 audit re-verified and corrected.
- [attention-matching-kv-compaction.md](../handoffs/active/long-context-program.md#track-attention-matching-kv-compaction) —
  Phase-F KVCOMM gate the source keeps as a separate fork from the restore-semantics work.
- epyc-orchestrator `464aca54` — DS-7 default-template prior-drift guard commit (tests:
  `test_dynamic_stack.py`, `test_stack_templates_v2.py`).
- Upstream llama.cpp #25913 / #26004 / #25592 (open) and #25472 (merged) — the hybrid
  checkpoint/save-restore cluster; performance-only, produces no wrong output.

## Compiled Update — 2026-08-23: the Qwen3.8 swap is LIVE — and the DFlash2 challenger stays on its experimental-runtime contract

**Confidence: verified** — Q38-T5's five-point checklist was executed against the live :8083
process (pid 896239), and the campaign posture is read from the handoff's receipt chain.

Sources: `handoffs/completed/mi210-serving-program.md` (Q38-T5/T6),
`handoffs/active/speculative-decoding.md`,
`progress/2026-08/2026-08-21-operator.md`, `progress/2026-08/2026-08-21-research-intake.md`,
`progress/2026-08/2026-08-21.md`.

### The swap is served: Q38-T5 stack start, `live == config` verified

The 2026-08-21 22:00Z start closed the swap campaign. Built-in stack-change gate PASSED at launch
(`promotion_gate: ok`, launch roles match registry); 15 servers healthy; five-point checklist all
green on :8083 (pid 896239): (1) serves `/mnt/raid0/llm/models/Qwen3.8-27B-Q8_0.gguf` with the
documented Unsloth template; (2) flags `--device ROCm0 --jinja --spec-draft-n-max 8` — the measured
optimum, live; (3) all four ggml libs from frozen v9 `build-hip` on the LIVE process maps; (4) KFD
count 4 (designed GPU co-tenancy: architect+vision+sd+embedder); (5) real generation correct
(17×23→391), `enable_thinking=false` live-confirmed (empty reasoning_content), VRAM 93% sampled
DURING the request. The **master-swapped ≠ lean-compiled ≠ derived-compiled ≠ served** chain from
the 2026-08-21 section is now closed at the last inequality: the derived plane's
Qwen3.8-27B-Q8_0 @ draft_max 8 (ratification `7483d7fb` executed and pushed; master swap
`b376dadd`, on origin since `bb405297`) is what :8083 actually serves.

**Operator flag, one observation:** the cold-start launcher rejected the `both` lineup (no fleet to
adopt) and fell through to priors at `--numa-mode=quarter` — HALF instances launched
(:8080/:8180/:8082/:8182/:8185/:8285), FULL instances (:8070/:8072) did NOT. Single-stream
frontdoor throughput therefore ran on halves; whether to restart into `both` (full+halves) is a
lineup-policy call left to the operator, not churned at 22:00. Root cause filed as **Q38-T6**: the
launcher NEVER reads `ORCHESTRATOR_STACK_NUMA_MODE` — mode is argv-only, and the cold-start
fallback at `stack_commands.py:1588` is hardcoded `"quarter"` (pre-dating the 2026-07-30 half-fleet
ratification) — so an unflagged cold start silently drops all three full instances
(frontdoor :8070, worker_general :8072, ingest_long_context :8085). Verified-safe recovery path:
`start --only frontdoor worker_general ingest_long_context --numa-mode both` + scoped
`reload orchestrator` (the `--only` clobber fix `f2ffd298`).

### The DFlash2 challenger: np1 sealed; grid + parity mandatory; the kernel-source frontier is closed by contract

Campaign state: **build / no-regression (GPU+CPU) / matched np1 complete** — manual PR #27342
forward-port on `ak/dflash2-qwen38-20260820` @ `2046c64e` (frozen v9 untouched; `a6b4b5263` remains
an ancestor, but DF2-2 stays open until the DFlash2 block-verify dispatch itself is proven rather
than inferred from source presence), full Release/gfx90a HIP build, CPU + real-model GPU smoke
passed, 36/36 np1 requests error-free, receipts SHA-256-pinned, GPU claims released, VRAM back to
the 13,094,912-byte idle baseline. The matched np1 numbers are compiled above (2026-08-20 section);
what the 2026-08-23 state adds is posture: **55.46 t/s at MTP n-max 8 is the PREDECLARED
single-stream comparator** — the decision rule was written into the campaign before np1 ran ("if
dFlash2 does not beat 55.46 t/s single-stream *and* hold up at np=8, it does not displace MTP"), so
the np1 result (+26.81% over the matched MTP arm) clears only the single-stream half.
**Remaining and mandatory: the np2/4/8 concurrency grid (DF2-5) and exact greedy parity (DF2-6)** —
DF2-5 runs three arms (none/MTP/DFlash2) at every point because the upstream concurrency report
(#27117) is DFlash-1, predates PR #27342, and carries a `--kv-unified` confound nobody has
controlled for; DF2-6 additionally needs the route-log proof that the block-verify workload
(`ne11≈8`) reaches the intended optimized dispatch, not the less-tuned path `a6b4b5263`'s
MTP-verify shape was tuned for. The registry carries the challenger as
`challenger_under_evaluation` / `np1_only_NOT_SELECTABLE` (`bd40ca94`) — decision context, not a
selection; `spec_type: draft-mtp` / `n_max: 8` untouched.

**Campaign contract (governs any future DFlash2 number):** this is the replacement campaign's
`experimental_runtime` sibling under the AutoKernel loop — a fixed, resumable receipt chain
(`experimental_build` → `cpu_gpu_regression` → `matched_np1` → `concurrency_grid` → `greedy_parity`
→ `decision`) binding candidate/build/model/protocol identities and, for GPU stages, the claim
window; **no DFlash2 result may enter the kernel-source champion frontier**; a stopped campaign
resumes at the first missing or invalid receipt and never reruns a sealed cell. The AMD negative
datapoint to hold in view: upstream #25117 reports DFlash at 0.48× baseline on an AMD APU
(gfx1151, Q4_K MoE target) — not our discrete MI210 dense Q8_0, but exactly the failure class
DF2-2/DF2-5 are designed to catch.

### Source References (2026-08-23 Qwen3.8-27B stack + DFlash2 posture)

- [`qwen38-27b-replace-qwen36.md`](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — Q38-T5 ✅ five-point live evidence + operator flag; Q38-T6 root cause and recovery path
- [`dflash2-block-drafter-experimental-build.md`](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — campaign state, predeclared comparator + decision rule, receipt chain, DF2-2/5/6 gates, #25117 negative
- [`progress/2026-08/2026-08-21-operator.md`](../progress/2026-08/2026-08-21-operator.md) — executed ratification `7483d7fb`, derived-layer verification, coordination sequence
- [`progress/2026-08/2026-08-21-research-intake.md`](../progress/2026-08/2026-08-21-research-intake.md) — fourth-pass ratification execution + validation, dFlash2 `challenger_under_evaluation` carried through the recompile
- [`progress/2026-08/2026-08-21.md`](../progress/2026-08/2026-08-21.md) — AutoKernel lifecycle (v20–v25) and the CPU-TP proposal; the governed loop the experimental_runtime contract routes through

---

## Compiled Update — 2026-08-23 (evening): the cold-start lineup fix, the slot save/restore path read live, and the CT-9 pilot decision

**Confidence: verified** — Q38-T6 is a landed fix with 290 tests; the H20/H21 findings are live-process reads from `/proc` with timestamps and a zero-compute code trace of `/v1/chat/completions`; the migration-state fix landed in `epyc-orchestrator` `98061c6b` with 75 disk artifacts inspected.

### Q38-T6 closed: the cold-start lineup defect is FIXED (orchestrator `96498c3d`)

The launcher NEVER read `ORCHESTRATOR_STACK_NUMA_MODE` — mode came from argv `--numa-mode` only, and the cold-start fallback was hardcoded `"quarter"` (`stack_commands.py:1588`, pre-dating the 2026-07-30 half-fleet ratification), so an unflagged cold start silently dropped the THREE full instances (frontdoor :8070, worker_general :8072, ingest_long_context :8085). Fixed three ways: (a) `cmd_start` fallback is now realized-fleet inference first, else the env var, else ratified `"both"`; (b) stale argparse help ("QUARTERS-ONLY…FULL_DISABLED") and the `_filter_by_numa_mode` docstring rewritten for the half-fleet reality (quarters retired 2026-07-30; `quarter` token = halves 2×48t; `both` is ratified production); (c) API-side producer-2 liveness veto corrected — a TOTAL cold start (nothing listening anywhere) is not the env=full poison signature; the veto now requires ≥1 live port anywhere, so a cold start accepts the lineup instead of logging a spurious "lineup rejected" and falling through to stale priors. Recovery path re-verified intact: explicit `--numa-mode both` still wins. 290 targeted tests pass.

### The slot save/restore path: ARMED, not dormant — and the post-migration request is a STRICT EXTENSION

The dormancy escape clause on the KV-migration row is **VOID**: `--slot-save-path /mnt/raid0/llm/cache/kv_slots/frontdoor` is set on all three frontdoor instances (8070/8080/8180, read from `/proc/<pid>/cmdline`), 75 `kv_migrate_*` artifacts sit on disk, live probes recorded forward=6 / reverse=4 with `n_aborted=0` (synthetic `old-sess_*` ids; newest artifact 2026-08-09 — exercise by production traffic in the last two weeks is unproven, but the path is wired, enabled and demonstrably run). Two live-process samples one day apart (2026-08-22T~14:43Z and 2026-08-23T07:52:51Z): same PID 2052930 on :8070, elapsed 18h35m, argv unchanged — `--slot-save-path`, `-ctk q8_0 -ctv q8_0`, `--reasoning off`, `--spec-type draft-mtp --spec-draft-n-max 4`, `-ub 8192` with **no `-b`** (independently confirming K4). The flag is emitted **unconditionally** for every role built by `orchestrator_stack.py:1471-1480`; `ORCHESTRATOR_REVERSE_MIGRATION` defaults to `"1"`. **Methodological lesson recorded to the minute:** two dive blocks appeared to contradict each other on whether :8070 had a listener — block 1 read `/proc` before the 13:17:35Z restart and was already stale when block 2 ran. Every `/proc`/`ss`/`ps` result quoted in a handoff must carry its timestamp, and a second sample if load-bearing.

**H21 (Z, answered in-session — a finding, not a task):** traced through `/v1/chat/completions` (`openai_compat.py`), `_context_parts_from_history` renders each history message as exactly one `"{Role}: {content}"` line — append-only, no summarisation/truncation/reordering/windowing — joined with `"\n\n"`, and `_combined_prompt_with_context` returns `f"{context}\n\nUser: {prompt}"`. So **turn N+1 begins with turn N's prompt byte for byte: a STRICT EXTENSION** — full prompt reuse across a migration boundary. Two bounded exceptions: **(a)** `context_compression` rewrites history above 8 messages but is OFF (default and fallback both `False`, string absent from the repo, absent from the live environment) — but it is a **one-flag divergence**: enabling it silently destroys strict-extension for every conversation past 8 messages; **(b)** `request.tools` — the native-tools block is appended *after* history, so the shared prefix ends at the previous turn's history and the tail re-prefills: **bounded and independent of conversation length, not a full re-prefill** — but a tools-carrying session never reuses its own last turn (this is arm E3 of G4). Scope: OpenAI-compat chat route only; says nothing about vision, completions, or non-OpenAI ingress. `--reasoning off` on the live process removes the thinking-block divergence separately.

**The misnamed `VERIFIED` migration state is fixed** (`98061c6b`): `_slot_save` now *returns* `n_saved` and `_slot_restore` returns `n_restored` instead of discarding the count into a log string; the forward path aborts on `n_restored != n_saved` **before** `advance(MigrationState.VERIFIED)` and before erasing the source slot; the reverse path carries the identical guard; `llama_server.py:1268/1284/1302` was fixed in the same commit (previously did not parse the body at all). The triggering input is on disk: of 75 slot files, exactly 9 are 752-byte header-only saves (next smallest 66,148,192 B — strictly bimodal), 4 of the 9 `old-sess_*`. Residual, deliberately not re-opened: the state now means *"the KV came back complete"* — strictly stronger than HTTP 200, still weaker than *"a token was reused"*; the reuse instrument (`timings.cache_n`) is what G4 reads. **#25592 is the LARGER exposure** and a v10 candidate: it fixes the live in-memory checkpoint path that runs on **every request** (not only migrations), is open upstream, absent from our tree (`server-context.cpp:2332-2337` still carries the unfixed `[TAG_CHECKPOINTS_FIX_POS_MIN]` TODO), and has four independent verifications including one on Qwen3.6-35B-A3B, our exact frontdoor model. Measurement: multi-turn agentic replay at 16K/64K counting forced full re-processing; a non-trivial rate makes #25592 a v10 candidate ahead of #26004. Do not conflate with the adjacent checkpoint cluster (#24055, #25472, #25592, #26004) — that cluster is entirely *performance* (lost reuse), no wrong output.

### The in-band error fail-open under the 2026-08-11 fix is now closed

The 2026-08-11 fix stopped *raised* exceptions becoming 200s, but the layer beneath still failed open: `LLMPrimitives.llm_call` does not raise — it returns `[ERROR: ...]` strings at start-of-answer, and those in-band failures reached clients as HTTP 200 assistant content (streaming closed `finish_reason: "stop"`). Now detected at the route via the canonical `inband_error_text()` rule: non-streaming → 502 `HTTPException`; streaming → terminal SSE `error` event + `finish_reason: "error"`; REPL path checks the raw result before the auto-wrap into `FINAL(...)`. A model answer *beginning* with `[ERROR:` is classified as a backend failure (codebase-wide convention); mid-answer occurrences stay 200 (guarded). 4 new tests failed against the unfixed code, 10/10 green after; 121 passed across the openai_compat surface.

### CT-9 — the pilot-adoption decision: HOLD all three roles, no fleet-wide extension, nothing reverted

Decision basis = production behavior over ~18 h (2026-08-22 13:55Z → 2026-08-23 08:00Z), NOT new benchmarks. **The window carried CALIBRATION traffic only — zero real user/autopilot traffic after 15:36:49Z** (autopilot stopped since 08-09; the 186 API completions and 4,943 server-side slot lines are E-7 recalibration runs). Operational signal: 0 server errors, 0 truncations, 0 slot-restore failures, 0 KV-migration events on :8070/:8080/:8180/:8083; one gateway-side 504 whose server-side completion returned 200; halves :8080/:8180 received zero requests ever. Decision lines: **frontdoor → HOLD** (E-7 stamps 82.5/37.5/55.0/32.5 reproduce CT-1b arm-2 live; revert is one line); **architect_general → HOLD** (first-ever stamps 85.0/27.5/47.5/22.5, cot 75.0 @4096; 282 clean slot releases, 0 errors); **coder_escalation → HOLD** (alias on :8083; no production signal exists — the cruxeval watch-item has NO basis in this window); **fleet-wide → NOT EXTENDED** (the adoption precondition "serves real traffic for a while" is unmet; extending unmeasured roles would void their CT-2 calibration slices on an unmeasured basis). What would flip a role to REVERT: any error/truncation/slot-restore signature or real-traffic quality drift — none observed. Follow-ups filed: **CT-10** (cruxeval watch-item re-check under real coder traffic) and **CT-11** (re-decide after the first non-calibration traffic signal). The KV-migration bug `98061c6b` is independent of the pilot (all 9 header-only slot files predate it by 3–4 weeks).

### Source References (2026-08-23 evening)

- [`qwen38-27b-replace-qwen36.md`](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — Q38-T6 closure (`96498c3d`): fallback chain, help/docstring corrections, liveness-veto fix, recovery path
- [`dynamic-stack-concurrency.md`](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency) — K4 (`-ub 8192` inert), the G4 scope correction + H20/H21 live reads (with timestamps), the `98061c6b` migration-state fix, the #25592 v10-candidate row, the strict-extension trace
- [`harness-selection-and-integration.md`](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — the in-band `[ERROR: ...]` fail-open closure (502 / terminal SSE `error` / REPL pre-check)
- [`qwen-chat-template-evaluation.md`](../handoffs/active/harness-program.md#track-qwen-chat-template-evaluation) — CT-9 decision lines with the calibration-only window evidence, CT-10/CT-11 follow-ups (template decision compiled in [Chat Templates](chat-templates.md))
- [`progress/2026-08/2026-08-23.md`](../progress/2026-08/2026-08-23.md) — the full CT-9 evidence bundle and the tier-1 backlog-pass context

---

## Compiled Update — 2026-08-27: Qwen3.8-Flash-Next-FP8 is acquired; evaluation starts at runtime qualification

**Confidence: verified for artifact identity and local storage; unmeasured for inference behavior.**

The official `Qwen/Qwen3.8-Flash-Next-FP8` checkpoint is now retained at
`/mnt/raid0/llm/models/Qwen3.8-Flash-Next-FP8`: 185,563,783,823 bytes across 145 files and 131
safetensors shards. Every advertised ModelScope SHA-256 passed, no partial files remained, and the
weight payload is pinned both to ModelScope revision `f88480ebce48d6daed69eac86aab43b4122ad799`
and checksum-identical Hugging Face weight revision `bcd9f01ddc9cff2316eb84281bebcd5b058bddce`.
This is acquisition evidence only; it says nothing yet about correctness, speed, or quality.

`INF-63` makes backend qualification the first dispatchable step. The architecture is `qwen4_exp`,
the block-FP8 payload is 172.82 GiB, and one MI210 has 64 GiB VRAM. On gfx90a, FP8 storage must not
be reported as native FP8 compute: the viable research path may instead use software dequantization
to BF16/FP16 and heterogeneous CPU/GPU placement. Production llama.cpp support is deliberately not
a dependency; the frozen production kernel and registries stay untouched while Transformers, vLLM,
SGLang, TokenSpeed, or an experimental llama.cpp branch are audited as research backends.

DeepSeek V4 Flash local testing is retired and its 265 GiB local model directory was removed. It is
not a local comparison arm for `INF-63`; vendor results may provide context but cannot replace a
protocol-matched local baseline. The future evaluation proceeds through bounded residency and
coherence smokes, text plus vision probes, performance/context/MTP measurements where supported, a
focused capability ladder, and a final `GO` / `WAIT` / `KILL` plus disk-retention verdict.

### Source References (2026-08-27 Qwen3.8-Flash-Next-FP8)

- [`qwen38-flash-next-fp8-evaluation.md`](../handoffs/completed/qwen38-flash-next-fp8-evaluation.md) — artifact identity, backend gate, measurement scope, and completion verdict
- [`progress/2026-08/2026-08-26.md`](../progress/2026-08/2026-08-26.md) — download completion, exact payload, integrity verification, and DeepSeek retirement record
- [`progress/2026-08/2026-08-27-codex-root.md`](../progress/2026-08/2026-08-27-codex-root.md) — session closeout and durable next action
- [`deepseek-v4-flash-0731-dspark.md`](../handoffs/completed/deepseek-v4-flash-0731-dspark.md) — historical retirement banner and deleted-artifact record

## Compiled Update — 2026-09-26 (research-intake orch-prior-art): the NUMA disaggregation stub is re-scoped

numa-prefill-decode-disaggregation.md was re-scoped 2026-09-26 to GPU-prefill / CPU-decode (intake-1810#02); its Phase 0 is the CPU-vs-MI210 prefill crossover (PF1).

This supersedes the example above that keeps the stub "active only for the Phase 0 xGMI KV-transfer falsification gate": the host is single-socket NPS4 and has no xGMI link, so that gate cannot run.

### Source References

- [NUMA prefill/decode disaggregation](../handoffs/completed/mi210-serving-program.md#track-numa-prefill-decode-disaggregation) — correction note, re-scoped Phase 0, NPD-1 reopen trigger.
- [MI210 big-model and acceleration roadmap](../handoffs/completed/mi210-serving-program.md#track-mi210-big-model-and-acceleration-roadmap) — PF1, the 2026-09-26 research-intake section.

**Confidence:** verified (documentation state of the owning handoffs).


## Compiled Update — 2026-09-26: Slot Telemetry Stays Internal, and Residency Swaps Wait for Session Quiescence

**Confidence: verified** for the llama-server source facts (v10 `server-context.cpp` @ffc1bac8) and the task designs; every cost below is **unmeasured** until HSF-1 and HSF-3 produce receipts.

**What llama-server can actually report** (from a read of the v10 source):
- Running and waiting counts are `llamacpp:requests_processing` and `requests_deferred`. They exist only with `--metrics`, which today is passed on the GPU launch path only. HSF-2 adds it to CPU launches in the next signed stack change.
- There is no KV-percentage signal, because KV is preallocated per slot at launch. The closest proxy is per-slot context fill from `/slots`.
- The `prompt_tokens_seconds` and `predicted_tokens_seconds` gauges are lifetime averages in v10 (`metrics_reset_bucket` is never set). TTFT and TPOT have to come from counter deltas, and those deltas exclude queue wait. Pending decode tokens are not exposed at all.
- Rule: never wire a vLLM-shaped KV% or a lifetime gauge into routing (intake-1797#01, intake-1798#02).

**The slot record uses GAIE proposal-003 semantics, internally only.** Its fields are `queued`, `running` and `kv_occupancy`, each labelled with its source. `kv_occupancy` measures context fill, not memory pressure, and it is not a routing input for GDN-hybrid residents. Beside those three sit EPYC-only fields: device class, NUMA node, residency state (including `UNKNOWN`), co-tenant count and measured t/s. Dynamo cannot hold these fields upstream: its CPU decode worker is untyped, and its default cost has no device term (intake-1817#2). Putting a GAIE/llm-d Endpoint Picker in front of the orchestrator is declined. llama.cpp is in neither engine mapping, the reference picker is round-robin, and the orchestrator already sees more than the protocol can carry (intake-1783#05, intake-1783#06).

**Swap cost C is measured, not imported.** HSF-1 writes a launch-phase receipt on every production GPU launch. The receipt records the stderr phase timings (start → load → loaded → health → first token), argv, binary and GGUF digests, and the page-cache fraction before exec. Once there are ≥3 model sizes with ≥5 hot receipts each, it fits C = a + size/b. That fit replaces the illustrative C=20 s in the dwell rule. The absolute reload seconds and the "~2% overhead" from 2605.19593 are declined as inputs: they come from single-request FP16 HF-Transformers on NVIDIA, with page-cache state not stated (intake-1787#02, intake-1787#04).

**Swap protocol amendment.** Draining at turn boundaries is necessary but not sufficient. A call boundary inside a live agent session is exactly where a model's window closes on a pending return: in Talaria's own round-scheduler ablation, disabling session-prefill raised p50 session completion from 189 s to 623 s (intake-1819#10).
- Model A is reclaimed only at session quiescence. The quiescence window τ comes from HSF-3's measured inter-call gaps. Talaria's τ=1 s is not carried over, because it is sized to its own sub-second gaps (intake-1819#12).
- When a swap cannot wait, first run `POST /slots/{id}?action=save` on every idle slot holding a tracked session. v10 allows a save only on an idle slot.
- `--cache-ram` does not help here: it is in-process and dies with the evicted server.
- A returning session's placement cost adds an explicit KV-recovery term: 0, a slot restore (same GGUF/quant only), or a full CPU re-prefill (intake-1819#5).
- There is ONE per-session table, the fabric's tracked-session index. HS-16 supplies identity, HSF-3 supplies the TTL, and KVU-14 reads the table rather than building its own.

**Session-keyed admission is gated on evidence of the eviction it would fix.** KVU-14 follows ThunderAgent's contract: under pressure, hold the next turn of idle sessions at admission, never mid-decode. It opens only if the G5 multi-session replay attributes at least 10% of prompt tokens to cross-session eviction at some N ≤ 2·np, in both measurement windows. ThunderAgent matched vLLM within noise whenever the working set fit (intake-1816#7).

**Declined.**
- Aegaeon-style token-level GPU multiplexing. It needs mid-decode preemption and in-flight slot save, which llama-server lacks (intake-1789#01, intake-1789#03).
- Talaria's cold-pool mechanisms, for the same reasons (intake-1819#8).
- Deploying upstream ThunderAgent or Dynamo's plugin. Both support only vLLM/SGLang backends (intake-1816#6).

The plan approval authorizes only HSF-1 and HSF-3, which are passive instrumentation and a log read. Everything else stays gated.

### Source References
- [Heterogeneous slot fabric residency](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency) — slot-record schema, HSF-1/2/3, the swap-protocol amendment, the recovery term, and the declines.
- [Contention model rider](../handoffs/active/numa-placement-and-contention.md#track-contention-model-device-and-load-axes-rider) — the llama-server capacity-signal map (C1-A5).
- [KV unified stack rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) — KVU-14.
- [Dynamic stack concurrency](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency) — G5 replay design; the GAIE EPP and ThunderAgent declines.
- [Within-role placement state machine](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine) — Dynamo's worker cost, the reference for any future replica load term.


## Compiled Update — 2026-09-29: the first live GPU A/B of the champion failed on its own checks, not the kernel — and the 27B now serves as `architect_critic`

**Confidence: verified** for the serving-state facts (the ARCHSWAP receipt, the :8083 relaunch, the read-only check suite: 24 cases, 0 failures against live :8083/:8086) and for the champion HIP build's static checks; **no GPU A/B number exists** — the live champion-vs-v10 comparison did not reach its first probe.

- **The ARCHSWAP is applied (signed 2026-09-28).** Flash-Next serves `architect_general` on `:8074`. The 27B on the MI210 serves `architect_critic` on `:8083`, together with `coder_escalation` and `ingest_long_context`. Voice turns still send their reasoning step to that 27B on `:8083`, now under the `architect_critic` role. `:8083` was relaunched on v10 through the stack in the 2026-09-29 07:05–07:09Z window, and the attested drift cleared. The `:8074` relaunch still needs a CPU-window reload.
- **The champion's HIP build could not be validated live because the MI210 is full.** The production 27B holds 67.0 of 68.7 GB. The V6R-4d A/B (order P C P on :8197, host threads on 72–79) was attempted in the :8083 window and aborted three times before the first probe. Each abort was an over-strict per-arm check; none was a kernel defect. `:8083` was restored on v10 each time.
- **Rules learned about checking a GPU llama-server** (all now `ab_probe.py` subcommands that print what they saw):
  - **Device residency is the PID's KFD VRAM** (≥1 GB), not the startup log. v10 prints neither `using device ROCm0` nor `offloaded N/N layers` at verbosity 3.
  - **ROCr's async-event thread** (wchan `kfd_wait_on_events`) has its affinity reset to CPUs 0–191 by the runtime, in all four live GPU processes. Report it, but do not fail on it. Every thread is named `llama-server`, so threads have to be classified one by one.
  - **Check placement again after the first request.** The OMP compute pool is created at the first compute, which was 60 s after start on production :8083.
  - **`/props` `speculative.*` reads `none`** on production :8083 even though it runs draft-mtp, so it cannot serve as a spec-decode check.
  - A pre-created `--slot-save-path` directory is required, or llama-server rejects the argument.
  - Under `pipefail`, `curl | grep -q` can give a SIGPIPE false negative. Capture the output instead.
- **SW-9 on GPU is still unexercised.** The champion `90c12df42` exports the draft-mtp `n_probs>0` `out_dists` path, and v10 GPU does not. The next available window (vision, `:8086`) can test identity, speed and residency only, because Qwen3-VL has no MTP drafter. The SW-9 check needs an MTP model: a :8083 window or the second MI210.
- **The second MI210 gates GPU work beyond the thesis.** GPU work now waiting on it: the champion's live GPU validation, a trained-escalation autopilot run on the swapped stack, and any second local 27B actor lane. Until it arrives, the campaign direction is infrastructure and design.
- **Concurrency on the 27B scales, but the unified KV pool binds.** Measured 2026-09-08: 79.25 tok/s at 1 slot, 109.41 aggregate at 2, 167.76 at 4. All slots share one 196,608-token unified KV pool. A full pool plus MTP has crashed the server, and long agent sessions (100–170k tokens) cannot run two at a time without per-lane caps. That is why DS41's second actor lane went to an external model ([Autonomous Research](autonomous-research.md)).
- **KVU capacity accounting:** RTG-19's SSU-F3 structural capacity model is done (2026-09-23). The open follow-on is SSU-F10, per-buffer VRAM logging on every GPU role. KVU-1d still has to replace the UNVALIDATED `vram_non_kv_gib` line.

### Source References

- [2026-09-29 workspace-8d :8083 window progress](../progress/2026-09/2026-09-29-workspace-8d-w8083-window.md) — the window, the three aborts, the hardened checks.
- [AutoKernel champion aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate) — V6R-4d: the HIP build, the abort log, the re-plan.
- [Speculative decoding MTP refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) — SW-9's GPU status.
- [Current campaign](../handoffs/active/CURRENT-CAMPAIGN.md) — ARCHSWAP applied; the second-MI210 direction.
- [CPU speech contention](../docs/reference/speech/cpu-speech-contention-20260924.md) — voice-turn routing to the 27B under `architect_critic`.
- [KV unified stack rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) — SSU-F3 done, SSU-F10 and KVU-1d open.
- [DeepSeek-V4.1-Flash evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) — DS41-C74/C75: the 27B concurrency figures and the unified-pool constraint.


## Compiled Update — 2026-10-03: the MI210 lineup changed, serving telemetry went live, and two inert-state incidents

**Confidence: verified** for the lineup, the telemetry deployment and the two incidents (commits, PIDs and
receipts in the sources). The prefill/decode-share figures are **log-derived analysis** of 09-24 → 10-01 traffic,
and that traffic was mostly the DS41 planner seat and the C95 harness experiment, not organic production use.

- **The MI210 lineup after STACKCHG-DFLASH2-20261003:**
  - :8083 serves the 27B on DFlash2 and holds 44.30 GiB.
  - Qwen3-VL-30B (:8086) is off the card: device `none`, tier WARM, NUMA_HALF_A (cores 0-47 + 96-143, `-t 48`,
    `--interleave=0,1`, pre-evict 40 GiB/node).
  - It could not stay: with DFlash2 the VL (19.26 + 3.19 GiB) no longer fits (66.75 > 62.00 GiB).
  - A default `start` does not launch it. `orchestrator_stack.py start --only worker_vision` starts it on demand,
    on cores that overlap the frontdoor.
  - Image requests are now refused (`ORCHESTRATOR_VISION_VL_BACKEND=server`), with no `llama-mtmd-cli` spawned.
    The refusal takes 27.9 s, not fail-fast (S-20).
- **Two stack-change pipeline bugs found while packaging, and fixed:**
  - **SCG-CAPACITY-FRESH.** `update` imported `stack_manifest` before rewriting the lean, so the import-time VRAM
    gate checked the OLD lean. With the VL still on the card, `update` was all green while a fresh import raised
    `ROCm0 OVERSUBSCRIBED by 3.16 GiB`. A new `serving_shape_capacity` step re-runs the gate in a fresh interpreter.
  - **SCG-LEAN-BOOTSTRAP.** Launcher↔lean parity is validated at import, so a tier flip could never compile. During
    `update` only, the lean step now derives the active set from `launch_manifest.yaml` plus master `shared_with`.
- **ARCHSWAP-4 is done (2026-10-01).** :8074 was relaunched under `architect_general` (PID 292218), and `status`
  showed every model server attest `ok`. Only ARCHSWAP-3b remains: the A-3 frontdoor scout-stage claim sample.
- **Host outage.** The host was down from about 2026-10-01 20:57Z to 10-03 03:20Z. After the restart every attest was
  `ok`.
- **`start --dry-run` launched the production stack** (INC-20261003-start-dry-run-launched-stack).
  - Only the `--migrate-to` path reads `--dry-run`. Without it, argparse accepted the flag and `main()` dispatched
    to `cmd_start`.
  - Orch `99e3e5fe` now refuses the combination (exit 2, pointing at `--validate-only`). Its tests drive `main()`
    with `cmd_start` booby-trapped.
  - This class of defect has shipped twice: `--validate-only` on 2026-08-12, and now this. SCG-INERT-FLAGS adds one
    structural test: every parsed option is either read on the dispatched path or rejected.
- **A runtime flag survived the reboot** (INC-20261003-runtime-flag-survived-reboot).
  - `POST /config` writes the gitignored `orchestration/runtime_flags.json`, and every API start reads it back.
  - So `repl_embedding_pool`, enabled for one experiment arm and recorded as "runtime-only", came back ON. That
    contradicts its kill rule's OFF default. It was reset at 03:51:31Z.
  - REPL-EMB-4.5: an experiment enable carries an expiry or an explicit restore step.
- **Per-call serving telemetry is live** (KVU-17 / UFH14-B5: orch `c6225e8b`, `f7fad574`, `9a0d38e0`; API reload
  04:59Z; era ST1 at orch `4e23e553`).
  - **Records:** one per llama-server call in `logs/serving_calls/serving_calls.jsonl`, with role, port,
    request_id, queue wait, the llama `timings`, the outcome (cancels included) and the orch commit.
  - **The chat-stream bug:** that path hard-coded `prompt_eval_ms = 0` and ignored the `timings` on the last chunk.
    Every streamed completion therefore logged zero prefill and no draft acceptance. A live :8083 call now records
    2,368 ms of prompt eval and 113 ms of queue wait.
  - **Lost progress rows:** each uvicorn worker buffered up to 10 rows, and an unclean shutdown dropped them. Rows
    are now flushed at task completion, after 30 s, or at exit.
  - **Launch banners:** every stack launch writes `logs/server_launches/<port>.json`.
  - **Test isolation:** a test wrote 2 synthetic `contention_denied` rows into the live progress file
    (SCG-TEST-LOGDIR).
- **Where :8083's time went (09-24 → 10-01, parsed from llama-server logs).**
  - :8083 was busy 272k s, 40% of the window.
  - Large prefills: 737 prefills of ≥8k new tokens took 79.8k s, 81% of its prefill time. The 535 of them where no
    slot held the prefix took 72.7k s (74%). Near-duplicate concurrent prefills took 20.9k s.
  - Decode by what the neighbours were doing (<32k / ≥32k context):

    | neighbours | decode tok/s |
    |---|---|
    | idle (solo) | 36.9 / 28.6 |
    | decoding only | 21.1 / 19.4 |
    | prefilling | 9.0 / 7.8 |

  - Neighbour prefill cost about 60.5k s of decode, about 22% of :8083's decode slot-seconds.
  - Prefill falls about 2.2–2.3× with context depth. GEMM cost per token does not grow with context, so this is
    attention cost.
  - Draft acceptance: 65.7% on 8070, 88.2% on 8074, 53.4% on 8083. This was before the DFlash2 swap.
- **The verdict from that analysis.**
  - **On :8083,** a 2× prefill speedup would save about 89k s, against about 27k s for a 10% decode speedup. The
    bigger lever is still caching and admission: shared-prefix reuse, staggered starts, `--cache-ram`, and KV
    pressure.
  - **On the CPU frontdoor (8070),** a 10% decode speedup saves 2.5k s, against 1.3k s for 2× prefill. The CPU
    decode campaign is the right target there.
- **`:8000` is not an OpenAI-compatible passthrough.** It has no `/v1/responses`, it replays streaming, and it
  returns no timings. Harness experiments therefore hit servers directly and bypass the gate (UFH14-B6).

### Source References

- [2026-10-03 workspace-ec progress](../progress/2026-10/2026-10-03-workspace-ec.md) — STACKCHG-DFLASH2 bring-up, telemetry, both incidents, the outage.
- [Stack-change governance pipeline](../handoffs/active/stack-lifecycle-program.md) — SCG-DRYRUN, SCG-INERT-FLAGS, SCG-CAPACITY-FRESH, SCG-LEAN-BOOTSTRAP, SCG-TEST-LOGDIR.
- [Incident log](../docs/reference/agent-config/INCIDENT_LOG.md) — INC-20261003-start-dry-run-launched-stack, INC-20261003-runtime-flag-survived-reboot.
- [Prefill/decode share review](../docs/reviews/prefill-share-20261003.md) — the 09-24 → 10-01 log analysis and its verdict.
- [KV unified stack rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) — KVU-17 serving telemetry.
- [Multimodal pipeline](../handoffs/active/speech-and-multimodal.md#track-multimodal-pipeline) — the VL placement and S-20.
- [Thesis experiment](../handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md) — ARCHSWAP-4 done.
- [Current campaign](../handoffs/active/CURRENT-CAMPAIGN.md) — the 2026-10-03 GPU posture block.
- [REPL embedding retrieval](../handoffs/active/harness-program.md#track-repl-embedding-retrieval) — REPL-EMB-4.5.

## Incremental update — 2026-10-06: unified-KV neighbour cost and masked-block skip

**Measured.** On the Qwen3.8-27B production-shape P3 probe, no-draft decode fell 32.6%, 49.5% and 59.5% with one, two and three parked ~99k-token neighbours; drafted decode fell 29.6%, 47.2% and 57.6%. A separate batch probe measured unified-KV vs no-unified-KV at −15.2% generation and −28.6% prefill. The first concurrency probe did not prove full-pool residency: max in-flight occupancy was 92,343 cells against a 300k criterion.

**Measured remediation.** The experimental KVU-19 masked-block skip made prefill chunks 4.5× cheaper at 240–280k occupied cells. In P3 v2 at ~355k cells with three parked neighbours, it changed drafted decode from 15.74 to 34.98 tok/s and no-draft from 8.45 to 21.53; output identity was equal ON/OFF. This addresses the measured decode tax in that setup; it does not establish full-pool concurrency or a general serving improvement.

**Code-read, not measured.** The DeepSeek long-context audit found final attention builds a dense `-inf` mask and concatenates the compressed plane each layer/step. Arithmetic estimates the concat at ~0.9 GiB per step at 32k and ~3.6 GiB at 128k; FA still skips masked cells, so the growing work is graph/mask/indexer/host-side. A depth profile or candidate run is still required; cap semantics remain open.

**Status.** The shared 393k unified pool was retained by operator decision. KVU-16 full-pool concurrent residency remained unproven; the masked-block skip was folded into the experimental champion and production promotion was deferred to a new validated version.

### Source References

- [KV unified stack rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) — KVU-16 residency gate and KVU-18/19 measurements.
- [AutoKernel champion aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate) — fold gates and P3 v2 serving-level A/B.
- [Current campaign](../handoffs/active/CURRENT-CAMPAIGN.md) — operator pool decision and coordinated GPU posture.
- [2026-10-03 workspace-ec progress](../progress/2026-10/2026-10-03-workspace-ec.md) — live pool bring-up and failed concurrency criterion.
- [DeepSeek-V4.1-Flash evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) — DS41-C123 code-read hypothesis, with measurement and cap-semantics gates still open.

## Incremental synthesis — 2026-10-06 root wrap

**Confidence: implementation and source-boundary findings; no general serving-latency result.** The post-manifest harness update found that prompt-cache save lines are TRACE-level in the frozen v10 server and absent at default verbosity; a diagnostic relaunch at level 4 is needed to inspect those events. The same update records removal of the `escalation_prewarmer` and the hot-prefix slot-save warming path, while retaining `--slot-save-path` for migration and compression uses. Separately, `prefix_stable_order` exists as a live runtime flag, while `per_query_material_at_tail` remains proposed and its design missed two call sites.

The next GPU serving work is still prospective: KVU-16g proposes first-prompt TTFT attribution, and YARN-E1-MEM proposes attribution of the long-prefill memory overshoot. The residency source update reports 19 journal records without session keys and zero eligible pairs, so it establishes no inter-call gap distribution. The October 3 campaign update also records the :8083 P3 result: three resident ~99K-token neighbours coincided with a 59.5% no-draft decode reduction. The operator kept the shared 393K pool and chose the masked-block kernel path; a later P3 v2 check on champion X matched the KVU-19 champion at L3. This is bounded evidence for that tested cell, not a fleet-wide serving result.

These updates identify what can be observed or measured; they do not show a fleet-wide latency improvement.

Sources: [Agentic serving harness fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes), [GPU serving tie-in program](../handoffs/completed/mi210-serving-program.md), [Heterogeneous slot fabric residency](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency), [KV unified stack rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout), [Current campaign](../handoffs/active/CURRENT-CAMPAIGN.md), [AutoKernel champion aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate).

### Supplemental serving findings — Oct 3–6 changed files

Q38-T7 now has a bounded production-shape result: on the parked-role, 24-prompt codified mix, DFlash2 delivered 60.02 versus 31.07 token-weighted tok/s (1.93×), with weighted acceptance 0.53 and zero drafting regressions. The long-context comparison to an earlier MTP run was 1.04/0.99/0.95/1.06× at roughly 2K/16K/50K/80K and crosses server-pool shapes; the 80K needle was confounded by the AutoKernel haystack. The 4-stream arm reached 20.84 aggregate tok/s, while TTFT was 40–164 s under prefill/decode interleave. This is a codified workload result, not organic-traffic acceptance or a general latency claim.

The residency audit adds a negative data-availability result: a 19-record serving-call journal census had no eligible keyed session pairs, so it yields no inter-call gap distribution. Synthetic source-boundary checks passed (21 fixtures in the NI10/NI32 sequence), but they validate schema/refusal behavior rather than live call joins. The region-lock follow-up found SMT siblings 160–183 were dropped from claims and could overlap a held 0–95 CPU window; a fix on an orchestrator branch passed 816 tests including 22 new tests and an end-to-end refusal, but had not merged or deployed. GPU tie-in updates add TTFT and YaRN memory-attribution tasks only; they contain no completed new serving measurement.

Sources: [Qwen3.8-27B replacement](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36), [heterogeneous slot fabric residency](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency), [shape-keyed contention gating](../handoffs/active/numa-placement-and-contention.md#track-shape-keyed-contention-gating), [GPU serving tie-in program](../handoffs/completed/mi210-serving-program.md), [Oct 3 workspace-ec progress](../progress/2026-10/2026-10-03-workspace-ec.md), [Oct 4 workspace-ec progress](../progress/2026-10/2026-10-04-workspace-ec.md), [Oct 5 workspace-ec progress](../progress/2026-10/2026-10-05-workspace-ec.md), [Oct 6 workspace-ec progress](../progress/2026-10/2026-10-06-workspace-ec.md).

## Incremental synthesis — 2026-10-06: :8083 batch-size and idle-slot stack change

**Confidence: verified by a serving proof on the relaunched server (single run).** STACKCHG-8083BATCH-20261004 (operator-signed) relaunched :8083 at 08:02Z on 2026-10-05 with `-b 512 -ub 512 --no-cache-idle-slots` (KVU-16f, UFH14-B4j). Proof items all passed: attestation and promotion gate, load VRAM 48.54 GiB, turn-2 `cache_n` 2407, decode-during-prefill gap within fit (solo decode 28.5/28.2 tok/s), coherence 20/24 byte-identical with the other 4 judged equivalent on review, and q38_t7 with DFlash2 at 35.74 versus 15.7 tok/s no-draft. Operational lessons: the GPU-window restore must run after releasing the gpu-quiet exclusive (the executor refuses while the device is held; :8083 stayed parked about 15 minutes), and `prompt_save` log lines are TRACE level (4) in v10, so a B4g re-run needs `-lv 4`. The harness cleanup deployed with the API reload deleted `escalation_prewarmer` and the hot-prefix slot-save warming path while keeping `--slot-save-path`.

Sources: [Oct 5 workspace-ec progress](../progress/2026-10/2026-10-05-workspace-ec.md), [8083 bring-up evidence](../artifacts/stackchg-8083batch-20261004/bringup_summary.txt), [Agentic serving harness fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes), [GPU serving tie-in program](../handoffs/completed/mi210-serving-program.md).


## 2026-10-06 per-call reader source acceptance

The [strict per-call reader](../docs/reference/serving-call-reader-contract.md) is published with native schema/hash/rotation/absence guards and the correct parent-request to judge-call join. Distinct backend attempts retain distinct IDs; no judge score duplication. [Original synthetic CI37443323928](../artifacts/ni07/run-37443323928/README.md) passes87/87 after MAIN reopened source/context/API custody. This establishes reader contracts only. Window aggregates and organic timing coverage remain unmeasured; no service was reloaded.

## 2026-10-06 standalone BSV input integrity

[Standalone report inputs](../docs/reference/bsv-standalone-input-integrity-contract.md) now reject malformed native booleans, IDs, containers, conflicting supported aliases and inadmissible existing dispositions before paired reporting. Valid native producer forms and stable/source ID distinction remain. [Corrected originalCI37454712581](../artifacts/ni07/run-37454712581/README.md) passes38/38 after MAIN full source/API review; original FALSE31/38 CLI fixture failure remains preserved. No campaign, journal, statistical threshold or live acceptance change.

## Incremental synthesis — 2026-10-07: gpu-quiet EXCLUSIVE starves under back-to-back shared claims

A GPU measurement window that needs gpu-quiet EXCLUSIVE can wait forever while AutoKernel lanes take shared claims back to back. Measured 2026-10-07 02:42Z: the Jet-Long 27B window stopped :8083, then the EXCLUSIVE acquire timed out after 600 s with FIFO admission off; the executor restored :8083 and the window was lost. A shared claim is never observed to be free, so absent FIFO default-on or writer preference an exclusive request cannot be served. Task GPUQUIET-WRITER-PREFERENCE (autokernel-concurrent-target-coordination.md); the scripts now use a prefill-only pattern with a 1800 s acquire timeout. Related: standing GPU-window approval branch (GPUWIN-STANDING-APPROVAL, gpu-serving-tie-in-program.md).

Sources: [pre-pause progress](../progress/2026-10/2026-10-07-workspace-ec.md), [concurrent target coordination](../handoffs/active/autokernel-loop.md#track-autokernel-concurrent-target-coordination).

## Incremental synthesis — 2026-10-20: slotdraft fold and np x ctx study reopening

**Confidence: session-reported.** The champion fold "slotdraft" (`e33229348` to `dd3d9721c`) ports upstream slot-save checkpoint persistence (#26004) and draft-state persistence (#30574); MTP acceptance after a slot restore measured 0.98-1.02x of live versus 0.53-0.71x before (ledger in [AutoKernel champion aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate)). The upstream mechanisms are discussed in `intake-2096#record` and upstream llama.cpp PR #30574. KVU-12 (CPU np x ctx study) was reopened with a driver and context bank on a research branch and a Tier-0 overnight window armed; unified-pool rollout context is in [KV unified stack rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout). Details: [kv-cache](kv-cache.md).

Sources: [Progress 2026-10-20](../progress/2026-10/2026-10-20.md), [KV unified stack rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout).

## Incremental synthesis — 2026-10-21: window discipline for GPU claims, slot-fabric analytics, and two speech-kernel serving facts

**Confidence: verified for the recorded rules and analytic results; the analytic HSF figures are derivations from logs, not new serving measurements.**

- **A GPU-only job claims only the CPU quarter that holds its host threads, never `0-95`.** The MI210 runner's host threads sit on a fixed quarter (KPF-18: 184-191, the SMT siblings of 88-95, q3). Wrapping a GPU run in `region-lock run --cpu-list 0-95` holds 96 cores for a job using 8 and idles every CPU consumer; derive the list from the runner's actual affinity. Origin 2026-10-21: such a claim idled the CPU from 08:52 to 09:20Z while CPU work was ready ([benchmark-analyst guide](../docs/guides/agent-workflows/benchmark-analyst.md)).
- **A scheduled window needs an executor, not only a notifier.** The W2 window ended at 04:44Z but its queue launched only at 08:55Z because the watcher was notify-only; 4h11m of a granted GPU window went unused. Arm a zero-token launcher that runs the queued command itself and records its start time, notify the session of the launch, and compare the launch timestamp with the window's open time at the first boundary (same guide; `agents/shared/OPERATING_CONSTRAINTS.md` Zero-Token Liveness Watching).
- **HSF-3.1 is NOT JUDGEABLE:** 0 eligible session-keyed completion-to-next-enqueue pairs (10 session_created records in 122 progress files, no client class), so no fractions are reported; HSF-3.1a files session-keyed gap logging with client class as the prerequisite (`/mnt/raid0/llm/tmp/analytics-20261020/HSF-3.1/REPORT.md`).
- **HSF-4 analytic half:** KV is 10.6-51 KiB/token (q8_0), 0.7-9.6 GB/PFLOP; reloading is 60-820x cheaper than re-prefill; 27B H2D crossover about 6 tokens; 27B resumed hit rate 0.963 token-weighted; append p50/p90/p99 467/5362/16413 tokens. The `--cache-ram` / slot-file source rate is unmeasured, so the box stays open (HSF-4 REPORT).
- **HSF-5 analytic half:** KV mirror 34,840 B/token (0.013% of the link), recurrent state 149.6 MiB must be checkpointed every >= 19 tokens per slot (per-token at 57.7% fails a 3% budget), host mirror 14.3 GB (q8); D2H, disk and gather rates unmeasured, so the box stays open (HSF-5 REPORT).
- **Speech serving.** The speech threadpool/barrier fix is in the speech champions only (not production); whisper's 2.4-2.5x missed its predeclared 5x total-latency target while qwentts passed (see the multimodal page, 2026-10-21). Any speech launcher still sets its own `LD_LIBRARY_PATH` and proves it with `verify_ggml_linkage.sh`. The Q38-T10.1 control arm passed and the serving-gate rule is predeclared, with no gate result yet (see the speculative-decoding page).

Sources: [benchmark-analyst guide](../docs/guides/agent-workflows/benchmark-analyst.md), [heterogeneous slot fabric residency](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency), [speech-v2 manifest](../docs/reference/kernel-manifests/speech-v2-manifest.md), [qwentts-threadpool progress](../progress/2026-10/2026-10-21-qwentts-threadpool.md).

## Compiled Update — 2026-10-21 (sweep 4): the Q38-T10.1 GPU phase, the champion GPU A/B, and the order of the champion bundle

**Confidence: verified (recorded runs with evidence trees) for the GPU results; the CPU phase and the CPU bundle (items a-d) have NO result yet and are not claimed.**

- **Q38-T10.1 serving gate, GPU phase: PASS under the predeclared Net-paired rule.** Run `sg-20261021T092041Z` (MI210, 09:20-09:33Z), Qwen3.8-27B Q8 `architect_critic` on the champion HIP build `4348de400`, spec off twice (A/A) then DFlash2 n-max 7. The rule file (sha256 `350a2a20...ffb3`) was written before the first output. 80 prompts, 78 clean (two truncated by the cap in every arm). A/A 80/80 token-identical; regressions R = 0, gains G = 0, p = 1.0. Informational only: the strict Clopper-Pearson upper bound on the regression rate is 3.77 percent (n = 78). The CPU phase is owed (slot about 14:30-16:00Z on q0+q1 under a build-role claim); the box stays unticked. The gate emits R, G and p itself now (Q38-T10.1a code).
- **Champion item e, GPU serving A/B: PASS.** Candidate C `f0c96dc1f` versus champion `dd3d9721c`, 27B Q8 DFlash2, 15 alternating pairs: C == P token-identical and P self-deterministic on all 30 arms; pp -0.99 percent and tg +0.27 percent, both inside the 2.00 and 2.75 percent floors. Block B (CPU bundle a-d, 11:25-12:32Z) then ran: DS41 C vs champion printed -12.821 percent against a 4.533 percent floor, but this comparison was subsequently declared VOID because both arms warmed from about15 to26.5 tok/s over the first three pairs; settled pairs were -2.3/+0.2 percent. It does not establish a regression; a fresh DS41-1017 baseline comparison remains armed ([owner correction](../progress/2026-10/2026-10-21-runner-3c4ca599.md)), Q38FN C vs champion +1.747 percent (no floor), and both greedy-identity checks were identical 3/3. The DS41-1017 smoke test passed (all_ok, champion and candidate token-identical).
- **Candidate C2 prep.** C plus Nemotron 3.5 Bolt (V11-097) plus the V11-098 guard is built as `experimental/c-plus-nemotron-bolt-20261021` @ `159767788`; CT-12.3b (V11-095) is being stacked as the security carrier; its pre-check gates run after 13:35Z.
- **A GPU-only job claims only its own CPU quarter.** The MI210 runner's host threads (184-191) sit on q3, so a GPU job claims that quarter, never `0-95`; the quiet host is for baselines only. The DS41-1017 target-only baseline is the next baseline: a launcher armed for 2026-10-22 06:30Z, gated on a fresh `SMOKE_OK`.
- **Dispatch logging.** The `dispatch.v1` write side (orchestrator `034113a4` fleet, `78f68032` passthrough and direct lanes) takes effect at the next stack start; WP-15 and HSF-3.1 stay open until two traffic windows exist. HSF-4's log half measured 16,087 requests (rho 1.325); WP-15 found 0 dispatch.v1 windows so far.

Sources: [Qwen3.8-27B replace Qwen3.6](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36), [AutoKernel champion aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate), [DeepSeek V4.1-Flash evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md), [Progress runner 3c4ca599](../progress/2026-10/2026-10-21-runner-3c4ca599.md), [Progress noninf-offline](../progress/2026-10/2026-10-21-noninf-offline.md), [Progress overnight GPU arm](../progress/2026-10/2026-10-21-overnight-gpu-arm.md)

## Compiled Update — 2026-10-21 (sweep 5): the earlyoom session kills, the compute filler protocol, the C2 re-gate and the GPU-frontdoor ruling

**Confidence: verified** for the incident facts (from the earlyoom hook log and session timestamps), the gate results and the rulings. The incident's survivor explanations are marked as inference in the report and stay inference here.

- **INC-20261021-earlyoom-session-kills.**
  - **What happened.** Between 15:56:59Z and 15:57:15Z, earlyoom (pid 3820) SIGTERM-killed a burst of processes. The hook log lists 12 kills, and the session overview counts 13 processes. Three of them were Claude sessions (3948550, 721113, 3944010); the rest were firefox, four codex processes, opencode, gnome-shell and a cite-check python. There was no API, tmux or container fault.
  - **Cause.** Two DS41-1017 CPU servers were running at once, each holding about 276 GiB of private RAM (the MXFP4 repack) plus about 463 GiB mapped. The W6.1 brief had not said "one server at a time".
  - **Why sessions died, not servers.** earlyoom runs with `--sort-by-rss` and `--ignore ^(llama-server|sd-server)$`, and kills below 20 GiB MemAvailable. The servers that caused the pressure were therefore immune, and the largest non-ignored processes (sessions, browsers, codex) died instead. This sharpens the 2026-07-29 earlyoom audit above: the ignore regex that protects the servers is the thing that makes the sessions the victims.
  - **What it cost.** A driver started inside a session shell died with it. The ds41-w5 `driver_aba.log` was 0 bytes; the report marks this as an inference.
- **Follow-ups to the incident.**
  - No memory sample exists for the trigger instant (`dmesg` is not permitted and there is no journalctl). NIB2-97 adds a 30 s MemAvailable/AnonPages/Cached/Mlocked/PSI sampler and a per-burst `earlyoom_audit.sh` snapshot.
  - NIB2-98 enforces the memory rule in tooling: a launcher/region-lock preflight refuses a load when MemAvailable minus the expected footprint is below 100 GiB.
  - The operator bundle RATIFY-HOST-MEMORY-RULES-20261021 (root `ed2eb9101`) is prepared and not yet applied. It carries three rules: one DS41-class server at a time with memory admission, detached drivers with a pidfile and an end flag, and no nested region-lock. It also carries a host earlyoom drop-in behind a dry-run gate, because the June earlyoom build predates upstream's `--avoid` fix.
- **Compute filler protocol** (`docs/guides/agent-workflows/compute-fillers.md`, root `5c3f15f4d`). This is how a block that ends early gives its gap to registered fillers without ever competing with the calendar.
  - A block that ends before its booked end writes `<block>_FREED`.
  - The calendar owner, workspace-58, then writes `grants/<filler-id>.grant` with `regions=`, `start=` and a hard `end=`.
  - The filler polls its own grant every 30-60 s with shell `sleep` only, no LLM. It runs only inside the window, under its own build-role claim: no grant, no run, and one grant is one run.
  - At `end` the filler stops new items, SIGTERMs then SIGKILLs the run by captured PID or process group (never by name), verifies it is dead, releases the claim and writes `.ended` with an rc (124 hard end, 4 refused, 2 unusable grant, 143 signalled).
  - **Filler rules.** Work must be resumable, so a slice of any size is useful. Fillers honour a STOP file between items and never enter a timing block unless granted. They respect the one-DS41-class-server rule and refuse while the scheduled runner for the same results file is live.
  - **Testing and current fillers.** A filler is tested before arming with `bash -n`, then a fake-grant and stub-runner dry run. The reference fillers are `ct18-worker` (one CPU quarter) and `ct18-arch` (mi210_0 plus host threads 184-191). The register `/mnt/raid0/llm/tmp/compute-flags/FILLERS.md` is a separate file from the calendar.
- **Champion candidate C2 replaces C.**
  - **Composition.** C2 is `experimental/c-plus-nemotron-bolt-20261021` @ `49550eda5`: C `f0c96dc1f` plus Nemotron Bolt (V11-097), V11-098, CT-12.3b (V11-095, as `9a44414c4`) and two test-only commits. The old "C2" name `b4dd52370` is retired in manifest row V11-095.
  - **Gates so far.** C2's Nemotron GPU leg passed (ROCm0 test-backend-ops on the Bolt ops, coherent at 52-55 t/s), and so did the `nemotron_omni` mmproj smoke. The DS41-1017 compare arm switched to C2 (`chained_launch_c2.sh`, start 2026-10-22T06:30Z). The CAS has not run; it is main's decision after the gates.
  - **Duties queued on the CAS.** CH-22 pings f8, workspace-58 and workspace-7b with the CAS sha. CH-23 folds V11-100 (the YaRN K-shift pure-rotation fix `b67a5b9bc`) after C2.
  - **CH-20.2.** `test-llama-archs` fixture generation aborts at `deepseek41` (`expert_feed_forward_length` not found). The fault was already there on the champion. Every fixture-dependent ctest therefore reads "Not Run" on a store build, so the gate accepts direct runs of `test-memory-can-shift` and `test-recurrent-state-rollback` until it is fixed.
  - **Lesson.** A dry run does not exercise the claim re-entry path: `bundle_gate_c2.sh` called a non-existent script inside the claim.
- **Q38-T10.1 serving gate: PASS on both phases, ticked.** This replaces sweep 4's "CPU phase owed".
  - The GPU run `sg-20261021T092041Z` gave R=0, G=0, A/A 80/80, with 2 truncated prompts excluded (n_clean 78). The CPU run `sg-20261021T130412Z` gave R=0, G=0, A/A 80/80, n_clean 80. The rule sha256 is `350a2a20...ffb3`.
  - The tool's top-level `parity: INCOMPLETE_OR_VOID` is an artifact of the two phases living in separate run dirs, not a voiding condition.
  - The orchestrator-repo copy of `serving_gate.py` still lacks the Q38-T10.1a Net-paired edits.
- **The frontdoor moves to a GPU when card 2 lands** (operator ruling 2026-10-21: "When the secon GPU is installed, the frontdoor model will move to one of the GPUs"). The GPU tie-in program's "CPU keeps frontdoor" premise and its D1 batch-shedding policy are marked superseded from that point. The CS-11 CPU-partition measurement was declined because it measured a configuration that will never be deployed. Speech placement is rescoped to card 2 (see the multimodal page).
- **Corpus retrieval flag-off ratified** (RATIFY-CORPUS-RETRIEVAL-OFF-20261021; research `ab702eca6`, orchestrator `792955fc`). It takes effect at the next stack start and ends the failed per-request lookup against the 651 GB index deleted on 2026-07-04.
- **Do not run operator commands or readers from the shared `/workspace` clone.** It is about 500 commits behind origin/main and carries dirty tracked files that conflict with upstream (NIB2-99). On 2026-10-21 a new ratify script was simply absent there. Operator bundles run from a fresh origin/main worktree.

Sources: [Incident report INC-20261021-earlyoom-session-kills](../artifacts/incidents/INC-20261021-earlyoom-session-kills/REPORT.md), [Compute fillers guide](../docs/guides/agent-workflows/compute-fillers.md), [Progress filler-queue](../progress/2026-10/2026-10-21-filler-queue.md), [Progress workspace-58](../progress/2026-10/2026-10-21-workspace-58.md), [Progress c2-regate](../progress/2026-10/2026-10-21-c2-regate.md), [Progress 3c4ca599](../progress/2026-10/2026-10-21-3c4ca599.md), [Progress sg-verdict](../progress/2026-10/2026-10-21.md), [AutoKernel champion aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate), [llama v11 manifest](../docs/reference/kernel-manifests/llama-v11-manifest.md), [Qwen3.8-27B replace Qwen3.6](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36), [GPU serving tie-in program](../handoffs/completed/mi210-serving-program.md), [Conversation stack](../handoffs/active/speech-and-multimodal.md), [Non-inference backlog](../handoffs/active/engineering-hygiene-backlog.md), [REPL turn efficiency](../handoffs/active/harness-program.md#track-repl-turn-efficiency), [Current campaign](../handoffs/active/CURRENT-CAMPAIGN.md)

## Compiled Update — 2026-10-22 (wrap-up sweep 8, workspace-f8 delta over sweep 7)

- **The queue validator enforcing "queued means ready" is on main** (`03a4b109d`, `a367d1df0`, operator D9 acks): ready=y needs ARMED plus a live launcher pid; ready=n rows are BACKLOG with blocker and owner; REGISTERED with ready=n is an error; terminal rows (COMPLETE/CANCELLED) skip field checks; `min_effect` accepts `n/a (<reason>)`. It is not yet called by any grant writer, so it gates nothing until that wiring lands (CTC-Q-A/B open). ([compute-fillers.md](../docs/guides/agent-workflows/compute-fillers.md), [autokernel-concurrent-target-coordination.md](../handoffs/active/autokernel-loop.md#track-autokernel-concurrent-target-coordination))

## Compiled Update — 2026-10-23 (wrap-up sweep 19, workspace-58): the HIP-graph VRAM leak does not reach the production :8083 argv

**Confidence: verified** for both slopes (own-PID KFD VRAM per request); the factor that makes the scratch shape leak is **not isolated** (GPU-LEAK-1e, optional).

- **GPU-LEAK-1d (3c4ca599).** At the exact production :8083 argv (27B Q8_0 + DFlash2, `-np 4 -b/-ub 512`, `--cache-ram 65536`, `--kv-unified`, q8_0 KV, v10 GPU store build), 40 requests per arm (fixed 4k plus varied 1k-16k): **1.7 MiB/request with HIP graphs on and with graphs off**. The 290 MiB/request of GPU-LEAK-1a is specific to the YaRN E1 scratch shape (`-np 1 -ub 2048 --cache-ram 0`, varied ~8k prompts). GPU-LEAK-1b closed with no production mitigation; graphs-off decode was 0.993x (indicative). The kernel fix (1c) stays open on `llama.cpp-experimental`.
- **Consequence for harnesses.** Eval and scratch servers that vary request shape on the v10 GPU build can still climb to OOM. Harness servers run graphs off for correctness and an own-PID VRAM guard for timing (compute-fillers duty 30); production launches are unchanged.

### Source References (2026-10-23 wrap-up sweep 19)

- [handoffs/completed/mi210-serving-program.md](../handoffs/completed/mi210-serving-program.md) — GPU-LEAK-1b/1d/1e
- [progress/2026-10/2026-10-23-3c4ca599.md](../progress/2026-10/2026-10-23-3c4ca599.md) — GPU-LEAK-1d result
- [progress/2026-10/2026-10-23-workspace-58.md](../progress/2026-10/2026-10-23-workspace-58.md) — section 19 (19.7)

## Compiled Update — 2026-10-24 (wrap-up sweep 9, delta over 2026-10-23)

- **HIP graph VRAM leak fixed and validated (GPU-LEAK-1c/1c-V).** Mechanism: one capture plus instantiate per request (prefill changes graph properties, decode recaptures) leaves the stale exec alive, about 290 MiB per request on the E1 scratch shape, below the 10 s idle sweep. Fix `0a1fa49ee` (upstream #26771 cherry-pick, HIP release plus re-instantiate, env-gated `GGML_CUDA_GRAPH_MEMLOG`): slope 0.0 MiB/request over 30 requests versus 290.27 on v10; decode 19.30 vs 19.08 tok/s (+1.1%, indicative). No upstream commit fixes a HIP exec leak. Production exposure is only 1.7 MiB/request on the :8083 argv, so the fold (CH-30) is not urgent and must be re-cut on `dcc853b55`.
- **M4 shortest-remaining prefill ordering implemented, built, not yet measured.** `--prefill-order {slot,srpf}` (default `slot`) and `--prefill-contend-cap N` (default 512, 0 = off) on `c6ca031ac`; off path leaves the loop body unchanged. HIP candidate build passed its 10/10 gate; the PB-HOL-1 head-of-line run is booked for 10-24.
- **Prefill-budget cost model needs a q axis.** Offline re-analysis: intercept and c-slope rise with decode rows (767/821/871 ms/iter at n = 1/3/4); leave-one-length-out P99 is 73.8 ms (n = 1) and 122.4 ms (n = 4), so 210.7 ms/iter is the conservative n = 4 margin. The run swept c at one q only, so the 0.9865 ms/token q coefficient is carried from the offline fit; a confirm run with `-ub` 256/1024 is prepared, not armed.
- **KV slot restore versus re-prefill, 27B.** Restore is 103-301x cheaper than the measured re-prefill (10.9/23.2/51.6 s at 8k/16k/32k, 1.37-1.61 ms/token). The per-role uncached-prompt histogram still rests on the 16,087-request log table (rho 1.325, ceiling alpha(B)*0.245, frontdoor 90.1% of requests under 1K); the serving_call/dispatch re-run (478/481 rows) is test traffic with nothing over 3,370 tokens and cannot replace it.
- **FD-DIV-1a: the GSQ IQ3_XXS fused-decode double free is fixed by `14c57cbe9`.** Fused ON is byte-identical to the graph path on 4 prompts (GSQ) and on UD-IQ4_XS; unpatched v10 still aborts (rc 134). On UD-IQ4_XS v10 fused-ON decode is about 1500-2000 ms/token versus 70-87 on the graph path (single runs); production keeps `GGML_FUSED_DECODE_OFF=1`. The ASAN repro port is FD-DIV-1b.
- **Operational:** actors keep fan-out orchestrator-owned (OAB-33 closed, no seat-prompt change); `ram_admit` is now enforced before all four AutoKernel server launches (DS41 class needs 739 GiB).

Sources: [GPU serving tie-in](../handoffs/completed/mi210-serving-program.md), [heterogeneous slot fabric](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency), [HSF-4 results](../docs/design/hsf-4-results-20261023.md), [CPU fused decoder blocks](../handoffs/active/kernel-champion-and-promotion.md#track-cpu-fused-decoder-blocks), [orchestrator actor backend](../handoffs/active/autokernel-loop.md#track-autokernel-orchestrator-actor-backend), [DS41 evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md).


## Compiled Update — 2026-10-24 (wrap-up sweep 23, workspace-f8): what the :8083 sampler settings rule out, and the host KV mirror cost

- **GPU-ZOS-2's greedy fast path cannot engage on production :8083 traffic.** The orchestrator always sends temperature 0.1/0.2 with top_k 40, top_p 0.95 and repeat_penalty 1.1, and the penalty alone disqualifies greedy-fast. Only `lazy-save` and `overlap-process` of `LLAMA_ZOS2` can move production. The design ceiling is 3.71% of step time (INDICATIVE). (Sources: `docs/design/gpu-zos-2-one-step-lag-design-20261024.md`; the GPU-ZOS-2.1 note in `handoffs/completed/mi210-serving-program.md`; the 10-24 progress shard.)
- **The host KV mirror (HSF-5) costing fired its prototype trigger.** The analytic KV tail is 0.44%/1.01% of a step in the worst case, so HSF-5.P was built behind `--kv-host-mirror` (default OFF). Its acceptance gates are predeclared: decode at most 3% slower, graph reuse at least 0.97, token-identical restores, replay at most 6 steps. (Sources: `docs/design/hsf-5-host-kv-mirror-costing-20261024.md`; HSF-5 / HSF-5.P in `handoffs/active/kv-cache-program.md`; `/mnt/raid0/llm/tmp/f8-launchers-20261024/hsf-5p/PREDECLARATION.md`.)
- **HSF-4/5 source rates are quoted from the graphs-ON step-7 run.** For example, tmpfs restore is 8.58 / 8.50 / 7.29 GB/s. The difference from graphs-off is attributed jointly to graphs ON, the HSA knob and the fresh-load history, not to graphs alone. (Sources: `docs/design/hsf-4-results-20261023.md`; HSF-4.G in the HSF handoff; `/mnt/raid0/llm/tmp/f8-launchers-20261023/kpf18-s1-step7-graphs-on/PREDECLARATION.md`.)
- **Lineup artifact pins are now strict at `start`.** All 16 lineup roles carry an HF revision and sha256, and a missing pin is fatal at `orchestrator_stack.py start` (not at `reload`). `start` reads the master registry from the shared research clone, so a stale clone refuses. The opt-out is `REGISTRY_ARTIFACT_PINS_STRICT=0`. (Sources: SEC-ART-1/1.1 in `handoffs/active/stack-lifecycle-program.md`; the 10-24 progress shard; orch main `1eff8145`.)


## Compiled Update — 2026-10-27: HSF C5 repair remains a model-free operations result

**Confidence: verified** for the accepted build and GPU-OPS record. The C5 repair restores the live-position save path and passed CPU/HIP build checks plus model-free restore/GPU-OPS validation: 429 cases and 1,391,627,616 D2H-poison/H2D bytes. The CSV artifact SHA-256 is `442f99d366d79206d6cdfa7e0c0e082e2475e8f0f59972eb60de9ba50cd454a6`; 690/686/734 are counts of positive DURING KFD/VRAM samples. The source and its private fork remain outside main/champion/production at this cut. This establishes a bounded backend-operations check; it says nothing about model inference, decode performance, or promotion. HSF-5.P remains open for remaining profile/graph follow-up.

Sources: [HSF-5.P handoff](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency); [C5 repair findings](../docs/design/hsf-5p-host-kv-mirror-findings-20261027.md); [WS58 results harvest](../progress/2026-10/2026-10-27-workspace-58.md); [wrap progress](../progress/2026-10/2026-10-27-codex-ni-01a16d6b.md).

## Compiled Update — 2026-10-27 (operator wiki sweep, workspace-58)

**Confidence: verified** unless marked.

- **UFH14-LB3-4: turning legacy parsing off is CONFIRMED against its predeclared rule.** 31 tasks x 3 reps x 2 arms (93 cells, 0 errors): pass 66.67% off vs 45.16% legacy, +21.51 pp, task-cluster bootstrap 95% CI [+11.83, +32.26]; turns -1.376 [-1.742, -1.011]. The turn-1 ms/token ratio of 0.6655 is INDICATIVE only, because host load was a median 93. The live `parse_events` watch half of the box is still owed. ([agentic-serving-harness-fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes); [2026-10-27 harvest](../progress/2026-10/2026-10-27-workspace-58.md); `/mnt/raid0/llm/tmp/f8-launchers-20261024/ufh14-lb3-4-confirm/VERDICT.json`)
- **HSF-5.P host KV mirror: decode cost FAILs its gate and no profile has attributed it.** Mirror ON costs +4.17% predicted ms/token against a <= 3% gate (B-Abar 1.82 ms/token; at least 0.51 ms/token must go). All five rocprof attempts failed or were invalid: P1 had its exports SIGKILLed, P2 hit a HOLD, P3 was blocked by Yama `ptrace_scope=1`, P4 diverged on the first request at token 45, and P5 failed its restore-state control. A 4-process determinism job did not reproduce P4. The restore difference is source-proven: lag mode saves only up to the latest valid recurrent checkpoint (4079 saved vs 4116 erased, 37 replay tokens), and C5 itself saves full live state. The repair (save drains to the live position, opt-in, default off) is built on C5 with model-free validation only; GPU attribution waits for an operator go, and the revival checklist is in the findings doc. ([HSF-5.P findings](../docs/design/hsf-5p-host-kv-mirror-findings-20261027.md); [vidya-belief-substrate-program](../handoffs/active/vidya-belief-substrate-program.md) VB-HSF rows; [2026-10-27 harvest](../progress/2026-10/2026-10-27-workspace-58.md))
- **Nemotron Bolt base build `59c1b915f` (indicative, no gate, host load ~98).** On MI210 it is coherent with reasoning on and off (8/8), uses 21.5 GiB VRAM with KFD residency proven, and reaches pp512 899.2 / tg128 53.4 t/s, with server tg 51.2. On CPU with 24 threads: pp512 56.1 / tg128 12.7. It is not citable as a champion speed claim. ([autokernel-champion-aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate) NEMO-LILI-1; [2026-10-27 harvest](../progress/2026-10/2026-10-27-workspace-58.md); `progress/2026-10/2026-10-21-nemotron-bolt.md`)
- **Kernel-store paths: `scripts/lib/executor.py` is a known v9 offender.** The freeze runbook now records that the orchestrator executor resolved `llama-completion` from the frozen tree's build dir, which is how the v10 cutover kept launching v9; the fix is pending on `refactor/scripts-cleanup-reviewed-01a16fc3@6efa5626`. ([kernel-freeze runbook](../docs/reference/kernel-freeze-runbook.md); [refactoring-multirepo-2026-10](../handoffs/active/engineering-hygiene-backlog.md#track-refactoring-multirepo-2026-10); [O6 checkpoint](../progress/2026-10/2026-10-25-cleanup-validation-01a16fc3.md))
- **Test suites must not load real models (2026-10-26 incident).** `orchestration/repl_memory/embedder.py` falls back to a `llama-embedding` subprocess when the embedding server is unreachable (`allow_subprocess` defaults to True) and can resolve the frozen tree's v9 `build/bin`. Tests that seed REPL memory therefore loaded bge-large on the host. The remedy is an autouse fake-embedder guard plus an exec tripwire on llama-*/.gguf; the embedder production fix merged as orchestrator `e1e3e59d7`. ([2026-10-26 log](../progress/2026-10/2026-10-26-workspace-58.md); [2026-10-27 harvest](../progress/2026-10/2026-10-27-workspace-58.md); [refactoring-multirepo-2026-10](../handoffs/active/engineering-hygiene-backlog.md#track-refactoring-multirepo-2026-10))

Sources: [agentic-serving-harness-fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes), [HSF-5.P findings](../docs/design/hsf-5p-host-kv-mirror-findings-20261027.md), [autokernel-champion-aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate), [kernel-freeze runbook](../docs/reference/kernel-freeze-runbook.md), [2026-10-27 harvest](../progress/2026-10/2026-10-27-workspace-58.md), [2026-10-26 log](../progress/2026-10/2026-10-26-workspace-58.md)


## Compiled Update — 2026-10-28 (launcher qualification, fixture evidence and native outcomes stay separate)

**Confidence: verified** for the committed source records and cited native-readout reports. The preparation checks establish a bounded packet or launcher property; they do not supply a model-quality, efficacy, performance, or promotion verdict.

- **Legacy REPL token metadata.** Orchestrator main `5fc31f09` now reports the actual turn-count interpretation, per-outer-generation limit and null total-generation limit when routing metadata is requested. It preserves current behavior while the A/B public contract choice remains open;27 fresh-base tests passed. This is disclosure of existing semantics, not an implemented total budget.
- **UFH14 serving-call integrity LB6.** The 106-case source suite and six fake-entry cases passed. The packet's source-bound PF used nonce `ae1b7fc54bb7a9d71ac789f97670c9800a47008f5036d868`, followed by admission and final-row validation 0/0. Its PF covered CPUs 26–27 although the row claims 0–23; normal-placement proof remains a live-entry check. This is LB6 serving-trace work, not the separate LB5.1 prefix-template task. The launcher was source-qualified for preparation only; no model/server result is recorded.
- **Run13/M4.** The engine fixture suite passed actual PASS/FAIL, load failure, STOP/HOLD, deadline, stale-marker, zero-incomplete, TERM/child-exit race, and owned-descendant drain cases. M4 C5/M4 flags, image inventory/hashes and linkage passed; the same-entry no-model host preflight and fresh row were handed to Claude, and the owner armed PID 2427508. The C2 native comparison still has no verdict. Separately, the reviewed M4 HOL-v2 mechanism result is PASS: B/A 0.9990076596 at512 and 0.9975592176 at2048, across12 valid collision rows. Source and predeclaration hashes matched. This supersedes the earlier harness-truncated attempt; the full M4 gate remains incomplete while its separate OFF controls finish. Four unclaimed short NI read-only Python calls overlapped22:40:49–~22:46, with unknown PIDs/affinity; the owner ruled no invalidation, which is a scheduling decision rather than a measured no-impact finding.
- **HIL discovery.** Four distinct 15-case shard rows cover the 60 fixed tasks and 180 rollout slots. Nine placement variants are validated; seven alternative placements remain unvalidated. Owner armed s0/s1/s2; s3 is held at the M4 SMT-sibling timing boundary. The original 20-task/60-run cohort reached 8/20 bands against a required 16–20. No actual HIL outcome is claimed for the new discovery cohort.
- **M4 OFF correctness readout.** The committed audit reports 7/7 request hashes and 21/21 response hashes checked, with outputs matching both C5 controls and no mismatch, nondeterminism, or incomplete item. The protocol is empty: this is a correctness observation, not a speed, quality, promotion, or whole-M4 claim.
- **HIL-16b preparation.** The previous v2 attempt rc75 was a disk-headroom partial. The replacement loops from the beginning, so it is a fresh attempt, not a resume; prior partial data remains separate. This does not establish the HIL-16b band or historical tool compliance. Separate HIL-16b packet work had a source-era k=3 replay and synthetic controls, but no inference result.
- **UFH14-LB5.1 is a different packet from LB6.** Its 27B scratch-server fixture pinned four original research fixtures and passed model-free HTTP/fault-lifecycle checks plus scoped admission; native production-server execution remained owed. Keep that historical prefix-template prep separate from the serving-call trace qualification above.

### Source References

- [Refactoring multi-repo handoff](../handoffs/active/engineering-hygiene-backlog.md#track-refactoring-multirepo-2026-10) — run13 child, HIL shard delivery, UFH14 qualification scope
- [Launcher repair and enrollment progress](../progress/2026-10/2026-10-28-launcher-repair-and-enrollment.md) — engine seal, current source/preflight results, HIL and CME caveats
- [Native repair packet checkpoint](../progress/2026-10/2026-10-27-native-repair-packets-2255.md) — M4 HOL, M4 OFF readout, HIL-16b and earlier packet boundaries
- [HIL-16b preparation](../progress/2026-10/2026-10-27-codex-refactor-01a16fc3-hil16b.md) — bounded replay and synthetic controls only
- [UFH14-LB5.1 preparation](../progress/2026-10/2026-10-27-codex-ufh14-lb51-prep.md) — separate prefix-template packet; native production-server execution still owed

Packet evidence: `/mnt/raid0/llm/tmp/refactor-01a16fc3/ufh14-serving-calls-ready/` and `/mnt/raid0/llm/tmp/refactor-01a16fc3/hil15-decision-cohort-ready/PLACEMENT-CHECKPOINT.json`; the latter records the exact per-placement pins and proofs. The M4 OFF native record is `/mnt/raid0/llm/tmp/refactor-01a16fc3/m4-off-native-readout/readout.json`.

## Compiled Update — 2026-10-31 (operator wiki sweep, workspace-58)

**Confidence: verified** for filed native results (ZOS serial tier, LEAK-1e) and source repairs; W5s census, HSF-13 profile and DS41 W5d1 are unrun; no speed, ship or serving-policy decision.

- **GPU-ZOS-2.3 serial fallback passes correctness; ship stays unauthorized.** The np4 gate R3 was INCONCLUSIVE_SERIAL_REQUIRED (A1/A2 token mismatch 24/24, m_AA=24; B2 20/24, F3 4/8). The serial tier (SA1/SA2/SB/SO, eight prompts, max_tokens 256, np4/ctx 393216) then agreed token-for-token including draft and accepted-draft counts: correctness PASS with `ship_authorized=false`; speed and remaining gates are required, and the np4 result is unchanged. The release/debug images needed a root-cause fix (archive with no .git gave GGML_COMMIT=unknown; ROCm cuid derives from source/output) before qualification. ([source](../handoffs/completed/mi210-serving-program.md))
- **GPU-LEAK-1e: no single factor removes the per-request VRAM growth.** Varying -ub 512, -np 4 or --cache-ram 65536 from the pinned E1 shape (15 requests each) all left own-PID KFD growth at ~290.27 MiB/request over requests 5-15 versus 290.26 for E1. This is a descriptive factor table: no interaction mechanism, mitigation or production decision. ([source](../handoffs/completed/mi210-serving-program.md))
- **Streamed-chat truncation and capacity gate repaired in source.** KVU-3a: streamed usage now drives the same context-limit classification as non-stream (209 tests across seven modules, orchestrator 61bf8518). KVU-13c: the capacity gate no longer runs at `stack_manifest` import; it runs explicitly in the pipeline check and start/reload handlers (152 controls). Separately, model-path validation now checks only files the stack launches (186 tests) and backend declarations require literal `verify_ggml_linkage: true`. No API reload or live config change. ([source](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout))
- **Serving-shape qualification states (W5s, HSF-13, DS41 W5d1) are preparation only.** W5s r7 qualified native width 1 (decode 208.093 s; cutoff rc75 drained) and the W1 four-cold-request multi-sequence prefill is UNREACHABLE under the frozen protocol; W3 half-A witnessed prefill split 2044+4 at ubatch 2048 and verify draft width 4. HSF PROFILE-6 R13 exceeded its 16 GiB native-output cap (17.31 GB peak) with no attribution verdict. DS41 W5d1 (1 warmup + 6 fresh 1017 CPU processes) is READY, unrun. ([source](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency))
- **Harness lesson: outer completion contracts, not native failures, caused most FAILED-RUNs.** Missing `--complete-cmd`, an absent host region-lock interpreter and launchers outside their declared scratch root withdrew or failed many packets (C6, KPF-18.1, FU-03, GNX R4) while native jobs returned rc0; GNX R4's required 37/37 native proof was still accepted. Disk-floor admission (150 GiB + reserve) also refused several FA4/HIL/KPF windows before native work. ([source](../progress/2026-10/2026-10-31-codex3-kpf181-fu03-results.md))

Sources: [gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md) · [kv-unified-stack-rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) · [heterogeneous-slot-fabric-residency](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency) · [ZOS serial R4](../progress/2026-10/2026-10-31-zos23-serial-r4.md) · [GPU diagnostics](../progress/2026-10/2026-10-31-codex3-gpu-ds41-lex.md) · [numa-topology-cutover-resume](../handoffs/active/numa-placement-and-contention.md)

## Compiled Update — 2026-10-31 (evening wiki sweep, workspace-58)

**Confidence: verified** for source/test facts; one-run results are descriptive, not gates.

- KVU-15d lease-ownership recording (94 tests), M-21 probe tagging, stack-template launch gate (115 tests) and machine-frame transport (fixture frames roughly halved; not a live bandwidth claim) landed as source changes. ([kvu15d](../progress/2026-10/2026-10-31-kvu15d-m21.md), [frames](../progress/2026-10/2026-10-31-codex3-mhs-machine-closures.md))
- Keeper v7 reaps one day after run completion and filing receipt (LOOP-23). ([progress](../progress/2026-10/2026-10-31-codex3-loop23.md))

## Compiled Update — 2026-11-01 (refusal records and admission-time lease evidence)

**Confidence: verified** for source/test and record-shape facts; no serving deployment or causal queue-latency conclusion is implied.

- UFH14-B6a records structured refusal `blockers` and `wait_ms`, with focused coverage across the refusal gates. The value is the observed wait in that admission decision; it is not total request queue time.
- KVU-15d snapshots whether a request held the long-prefill lease at admission. Read that ownership field together with its admission verdict; do not treat it as a causal estimate or equate it with all pre-dispatch waiting.
- Two preparation terminals are negative qualification evidence only: RUS-3-TRUNC's smoke failed rc1 before native events and lacked `latest-collection.json`; the F2 smoke timed out without an eligible GPU/q3 window. They produced no cohort or decode-stall result.

Sources: [serving-harness fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes) · [KV unified-stack rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) · [REPL turn-efficiency handoff](../handoffs/active/harness-program.md#track-repl-turn-efficiency) · [NI wrap progress](../progress/2026-11/2026-11-01-codex-ni.md)

## Compiled Update — 2026-11-01 (incremental source review)

**Confidence: scoped to cited records and source controls.**

- Stack launch validation now checks the resolved active template before capacity or launch effects; the older nine-error template inventory is historical. Same-ticket lease telemetry is a source-control result, not a reload. ([stack cutover](../handoffs/active/numa-placement-and-contention.md); [KVU](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout); [model integrity](../handoffs/active/stack-lifecycle-program.md#track-model-artifact-integrity))
- Queued qualification, keeper succession, midnight admission and exact row-text identity remain separate operational contracts; partial or failed launches do not become measurements. ([fleet backlog](../handoffs/active/engineering-hygiene-backlog.md); [loop fleet](../handoffs/active/coordination-and-churn-pipeline.md#track-loop-owned-fleet-implementation); [speculative harness](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh))


## Compiled Update — 2026-11-01 (source-delta review)

**Confidence: scoped to cited source records; proposed work and partial runs are not acceptance.**

- The 27B post-compaction paired treatment timed out without exact restoration, so no paired cache/prompt measurements or keep verdict exists. Refusal records and parked-role escalation have source fixes with tests; live adoption is not implied. [Source](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes)
- A deterministic lock-fairness negative control passed 24 tests and deliberately fails the three FIFO-off assertions; source verification does not imply default-on deployment. Other additions repair historical evidence metadata. [Source](../handoffs/active/autokernel-loop.md#track-autokernel-unified-surface-program)
- Opt-in machine frame drops only an equal duplicated alias; 143 API and 15 page controls passed. Fixture bytes reduced 47,524 to 24,580 and 91,652 to 46,835; no live bandwidth, producer-work or deployment outcome is claimed (APP ec6f8176; ROOT 8318ce32). [Source](../handoffs/active/coordination-and-churn-pipeline.md#track-dashboard-architecture-restructure)
- Registry master ubatch default is corrected to 2048; both script executors do read it, contrary to the original premise. Lean compilation preserves 23 active roles; the separate shared full-registry target was still 8192 at observation, with no deployment claim. [Source](../handoffs/active/numa-placement-and-contention.md#track-dynamic-stack-concurrency)
- The production llama-server log-retention hole remains open: prior append change was in an uncalled legacy script and did not diagnose production. A later wrapper default-path fix is separate and cannot establish the cause of the historical gap. [Source](../handoffs/active/autopilot-program.md#track-evidence-plane-instrument-repair)
- GPU-ZOS atomic R6 captured 48 fresh responses with rc0 but decision is INCONCLUSIVE: the predeclared six-pass analysis equations are incomplete; prior S and NF are four-pass values. No SHIP. GPU-ZOS-2.2 is reopened because original kernel-store/independent-byte/GPU-test rule was not met. [Source](../handoffs/completed/mi210-serving-program.md)

## Compiled Update — 2026-11-01 (operator wiki sweep 2, workspace-58)

**Confidence: verified source records; most items are software/model-free controls or failed-run filings, not measurement verdicts. Proposed work is labelled as such.**

- DF2-12.1 np4 parity: a frozen 304-completion manifest (frontdoor draft-MTP np4/nmax4, architect DFlash2 np4/nmax7) is prepared but unissued; the rollback-test rc1 was a test-oracle defect (see speculative-decoding). The frozen-v10 vocabulary preflight counted 261 tokens per salted prompt and the launcher refuses `UNREADY` until native `/apply-template` and `/tokenize` proofs exist. [progress](../progress/2026-11/2026-11-01.md)
- TB-5 makes `max_tokens`/`reasoning_budget` a per-request routing output (explicit caller values win; 55 tests); CS-16 adds a structured display payload and short spoken profile; P6.5 retired `/api/kernel*`. [reasoning-effort](../handoffs/active/context-and-token-economy.md#track-reasoning-effort-levels), [progress](../progress/2026-11/2026-11-01-codex-ni-01a16d6b.md)
- LOOP-8: launcher verbosity dropped from `-lv 4` to 3 on four launchers (two logs held 4.23 GiB), keeping YaRN proof lines. [non-inference backlog](../handoffs/active/engineering-hygiene-backlog.md)
- TD-23.D1 prep: LiquidAI d1-2B-GGUF Q8_0 and BF16 acquired and hash-verified; qualification, parity and quality not run.

## Compiled Update — 2026-11-01 (10-31 intake deep dives, workspace-58)

**Confidence: dive-verified source readings; paper and vendor numbers are claims, not local measurements, and every derived task is proposed, not run.** Source record: [ws58-20261031 deep dives](../research/deep-dives/ws58-20261031/README.md).

- `/v1/systemone` decision endpoint (intake-2593#record; [w3_dec](../research/deep-dives/ws58-20261031/dives/w3_dec.yaml)): choice/score/noul only, probabilities are softmaxes scaled by GGUF `decision.temperature.*` keys, not guaranteed calibrated. Frozen v10 does not contain it (git check); LFM3/d1 need build >= b11960. W3DEC-3: measure on a pinned upstream scratch checkout and port to experimental only if the screen promotes. The champion fold CH-36 ([w5_fold](../research/deep-dives/ws58-20261031/dives/w5_fold.yaml)) is gated on the TD-23.D1 parity and batch-invariance gates.
- Issue 30064 (intake-2594#record) was dive-overturned: the Q8_0 decision-head collapse (0.540 vs BF16 0.994) was a Metal fused MUL_MAT+ADD bug, not quantization. Lesson: per-backend parity against a reference is the only safe gate. Batch invariance (intake-2595#record): a non-causal decision model's answer moved 0.2839 -> 0.449 when co-batched; upstream cbe28bb3 (intake-2599#record) keeps non-causal sequences in one ubatch and CH-33 folds it as a safety fix. Proposed TD-23 gates: W3DEC-1 BF16/Q8_0/HIP parity (>=30 fixtures, stop at |dp| > 2.2e-2) and W3DEC-2 co-batching invariance at 1e-3. Owner [typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane).
- Upstream `seq_rm` with n_rs_seq=1 returns true but leaves recurrent state modified (intake-2597#record; [w4_up](../research/deep-dives/ws58-20261031/dives/w4_up.yaml)); closed with no fix, spec-decode only, and the first bad commit is in our frozen tree. The qwen4exp dirty-context rollback failure (intake-2598#record) is reporter-asserted and untested on our binary. Proposed W4UP-1 (temp-0 np>1 token-identity probe on :8070 and :8083) and W4UP-2 (rollback test on the experimental binary).
- Hybrid decision models at parallel 4 re-process the shared prefix per slot (intake-2602#record, open, unconfirmed); the reporter's local fix gives 3.8x decisions/s. Draft PR #29832 (intake-2601#record) reads typed decisions from ordinary chat models; W4UP-3 pins the build set for the d1 screen (intake-2600#record).
- AKV agent cache editing (intake-2590#record; [w2_kern](../research/deep-dives/ws58-20261031/dives/w2_kern.yaml)) is single-agent drop/repos, not cross-agent KV transfer; its serving gains (1.36x mean latency on 8x A800) do not transfer to llama-server or hybrids. See kv-cache.
- Looped models on the GPU ([w5_gpu](../research/deep-dives/ws58-20261031/dives/w5_gpu.yaml), byte arithmetic, not measured; intake-2585#record, intake-2586#record): a loop of L costs ~1/L aggregate decode, and Ouro-1.4B is KV-bound beyond ~123 tokens. Proposed GPU-LOOP-1 build and roofline, GPU-LOOP-2 reliability-worker probe, GPU-LOOP-3 per-request loop dial.

## Compiled Update — 2026-11-01 (intake dive digest backfill, batch b, workspace-58)

**Confidence: verified** — 5 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


### Run 2026-10-20, IDs 2116–2190 — [digest](../research/deep-dives/intake-digests/2026-10-20-ids-2116-2190.md)

- intake-2119#record (DualPath): Citable for the token-count-proxy, two-dimension decode-side routing rule with a 1.05 x mean threshold, the cache-compute-ratio metric with its 50x model spread, and the working-set discussion. Verdict adopt_patterns, integrated; linked to within-role-placement-state-machine.
- intake-2126#record (NanoFlow): Citable for the exact async-batch-formation contract (batch i+1 formed before i completes, one extra step of EOS lag, under 1% only because mean decode exceeds 100 steps) and the per-layer write-through KV design. Verdict adopt_patterns, integrated; linked to gpu-serving-tie-in-program.
- intake-2129#record (HISA): Citable for the block-then-token indexing structure, the O(L/B + mB) cost model and GPU-measured speedups with their conditions (A100 kernel, 8xH200 SGLang, 128K, concurrency-dependent TPOT). Not cited as an end-to-end result for our hardware. Verdict worth_investigating, disposition monitor.
- intake-2131#record (CONCUR): Citable for one thing: an AIMD agent-admission window gated on high KV usage and low hit rate beat fixed caps on GPU+SGLang offline batch. Numbers are vendor-reported and configuration dependent. Verdict worth_investigating, integrated; linked to kv-unified-stack-rollout.
- intake-2136#record (DeepSeek V4.1 Flash deployment post): Parent text of the vendor Q&A in intake-2116#record and adds little engine detail. Citable for the SWA-state-not-persisted design with vendor-reported 180 s / above 98% figures and the V4-versus-V4.1 capacity change. Verdict adopt_patterns, integrated; linked to heterogeneous-slot-fabric-residency.

## Compiled Update — 2026-11-01 (intake dive digest backfill, batch d, workspace-58)

**Confidence: verified** — 5 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


### Run 2026-10-30, IDs 2511–2521 — [digest](../research/deep-dives/intake-digests/2026-10-30-ids-2511-2521.md)

- intake-2514#record (llama.cpp PR 31086 DSV4.1 flash): upstream deepseek41 layout (single per_layer_token_embd, BF16 table, ple.* keys) in release b11870; the stage-1 MXFP8-drop request was reattributed to #30817. Our DS41 port reads only the antirez layout, so upstream-layout GGUFs are not loadable. Linked to deepseek-v41-flash-evaluation.

### Run 2026-10-31, IDs 2546–2602 — [digest](../research/deep-dives/intake-digests/2026-10-31-ids-2546-2602.md)

- intake-2562#record (Resin inference-engine library): technical filing accurate; the 'no numbers' note was corrected. Value lies in the unified pool with recurrent-state prefix snapshots at LCM-aligned boundaries and in its AK-loop skill prompts; performance claims not cited. Integrated via autokernel-research-loop and kv-prefix-fork-and-paged-attention.
- intake-2571#record (Parallel Loop Transformer paper): stage-1 author list was partial (first author Bohong Wu, ByteDance Seed); the only primary wall-clock decode evidence in the group, valid for GPU memory-bound MoE serving with KV-sharing, with no CPU/EPYC evidence and unreleased models. Integrated via gpu-acceleration-path.
- intake-2584#record (LoopCoder-v2): a vendor 7B PLT coder reports 43.0 to 64.4 on SWE-bench Verified at R=2 with R=3/4 regressing, harness unnamed, no timings; speed or near-constant-latency claims are not measured and loop count is not a runtime dial. Integrated via gpu-acceleration-path.
- intake-2599#record (llama.cpp PR 30408 vllm d3 multi-seq): ubatch-split fix for non-causal and output_all multi-seq batches; not a requirement for MTP/DFlash2 np>1 identity (causal), needed only if the d1 screen build serves a non-causal or embedding-mode decision model at np>1. Integrated via typed-decision-plane.

## Compiled Update — 2026-11-01 (intake dive digest backfill, batch a+c+e, workspace-58)

**Confidence: verified** — 15 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


### Run 2026-10-20, IDs 2063–2115 — [digest](../research/deep-dives/intake-digests/2026-10-20-ids-2063-2115.md)

- intake-2105#record (llama.cpp slot save with media PR): merged 2026-08-12 but absent from v10 and the fork; no bearing on text-only context banks except a hazard from the changed on-disk slot file format. Verdict not_applicable; linked to autokernel-champion-aggregate.md.

### Run 2026-10-21, IDs 2214–2340 — [digest](../research/deep-dives/intake-digests/2026-10-21-ids-2214-2340.md)

- intake-2214#record (susun X note): Practitioner read of DeepInfer; usable only for the author's own routing heuristics as design hypotheses and the pipeline-vs-expert-parallel prefill position, since DeepSeek figures must be cited from the article and code entries. Adopt-patterns, integrated; linked to numa-prefill-decode-disaggregation.md.
- intake-2215#record (vLLM-Ascend ShortRequestFirst): A shipped, default-off waiting-queue shortest-first-with-aging policy; its value is the tuning doctrine (threshold at the prompt-length valley, P70-P85 start, aging bound from the long-wait tail) and cheap observability. Adopt-patterns, integrated; linked to kv-unified-stack-rollout.md.
- intake-2217#record (EWSJF scheduler): Citable only for the shape of a waiting-queue ordering score (wait time over estimated prefill cost plus a log-length boost) and the observation that learned lane counts with adjacent partitions help. Adopt-patterns, integrated; linked to kv-unified-stack-rollout.md.
- intake-2218#record (Medha long-context serving): Strongest written argument that head-of-line blocking from mixed short/long traffic is solved inside an instance by time-budgeted chunked prefill; its single pool experiment is the only counter-evidence cited. Adopt-patterns, integrated; linked to gpu-serving-tie-in-program.md.
- intake-2219#record (Fairness-aware chunked-prefill scheduling): A textbook aging ordering (wait time minus remaining work) in a Sarathi-style chunked-prefill engine, measured only against FCFS on an 8B model at small context. Adopt-patterns, integrated; linked to kv-unified-stack-rollout.md.
- intake-2220#record (GreenLLM): A GPU-DVFS energy paper whose length-routing stage is an undirected example (two identical prefill workers split near 1024 prompt tokens, no selection method). Adopt-patterns, integrated; linked to within-role-placement-state-machine.md.
- intake-2221#record (FlowPrefill): Answers a different question than the KVU-16g prefill budget: that bounds neighbour prefill per iteration while a slot decodes, whereas FlowPrefill addresses preemption among prefills. Adopt-patterns, integrated; linked to gpu-serving-tie-in-program.md.
- intake-2222#record (LAPS length-aware prefill): Peer-reviewed (MLSys 2026) statement of intra-prefill long/short interference and one remedy: never batch a short prefill with a long-prefill chunk in the same forward pass. Adopt-patterns, integrated; linked to gpu-serving-tie-in-program.md.
- intake-2223#record (SLOWeave deadline-aware chunking): The same fixed-time-budget-with-cost-model mechanism that KVU-16g already ships and PB-QCOST-1 already calibrates, presented as new. Adopt-patterns, integrated; linked to gpu-serving-tie-in-program.md.
- intake-2295#record (Block-Attention): Not proposable against live roles: it needs a block-fine-tuned model and a pure-attention shiftable KV, neither of which exists in the lineup; the '<=1% gap' claim is not cited. Worth-investigating; linked to repl-turn-efficiency.md.
- intake-2297#record (CacheClip): Independent numbers confirm selective-recompute KV reuse is lossy (15% NIAH, 9% LongBench at 20% recompute, widening with length); not to be ported to hybrid live roles. Worth-investigating; linked to repl-turn-efficiency.md.

### Run 2026-10-22, IDs 2386–2458 — [digest](../research/deep-dives/intake-digests/2026-10-22-ids-2386-2458.md)

- intake-2389#record (TraceLab): the three abstract claims were confirmed with exact numbers from the paper, repo and collector code. Verdict worth_investigating as a coding-agent workload characterization; linked to agentic-serving-harness-fixes.md.
- intake-2430#record (Autellix): the accumulated-service-time key was confirmed, but the headline speedup is against a no-prefix-cache baseline; real gain over prefix-cached FCFS is about 2-4x on A100 vLLM. Verdict worth_investigating; linked to dynamic-stack-concurrency.md.

### Run 2026-10-22, IDs 2461–2493 — [digest](../research/deep-dives/intake-digests/2026-10-22-ids-2461-2493.md)

- intake-2468#record (disaggregated-llama.cpp fork): Base, commit and mechanism confirmed; added HIP/CPU absence, Blackwell-only scope, documentation inconsistencies and the port cost versus v10 (not an ancestor). Worth investigating; no handoff linked.

## Compiled Update — 2026-11-01 (intake dive digest backfill, batch f, workspace-58)

**Confidence: verified** — 1 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


### Run 2026-08-03-ids-938-990 — [digest](../research/deep-dives/intake-digests/2026-08-03-ids-938-990.md)

- intake-958#record (QuixiFlow vLLM fork): The dive found main is zero-delta and the three stale branches are far behind; the flagship rocm-fp8-marlin branch provably does not build (missing .cu files, an undefined fp8_marlin_gemm symbol). The FP8 concept duplicates the existing MMQ/dequant path and serving is llama.cpp. Verdict not_applicable, dive-verified.

## Compiled update — 2026-11-04: GPU claim path, scorer controls, MTP and KV diagnostics

- **GPU host claim path (P2-5g).** Source review at orchestrator `326f5027` shows production `architect_critic` (:8083) pins host threads to SMT `184-191` but the compiled topology (`smt_siblings="drop"`) gives it empty CPU regions, so direct dispatch takes no q3 lock. The default-off shadow lease still folds those CPUs to q3. Empty claims do not show an absence of physical SMT contention with `architect_general` (`0-95`) or frontdoor half B. No serving config was changed.
- **P5-2a scorer controls.** The pinned Astropy scorer (`astropy__astropy-12907`) passed gold/no-op controls: gold 2/2 FAIL_TO_PASS and 13/13 PASS_TO_PASS; no-op failed the expected 2/2 and passed 13/13. Broader P5-2 scorer coverage stays open; no model-quality claim.
- **Real-MTP lifecycle build.** The full real-MTP lifecycle executable build (`cafe4-v10-mtp-lifecycle-build-r2`) filed PASS as a build-only result. Three native lifecycle qualification attempts then failed (missing `load_mtp=true`, namespace mismatch, misspelled linker args); the lineage is parked, with no native lifecycle outcome claimed.
- **Speculative windows.** SR-6 closed under its predeclared any-UNKNOWN futility rule (UNKNOWN DrainError); SR-7 W1-W3 recorded 0/90 completed per window. No confirmation or registry authority follows.
- **KV/MTP records.** CPU-FA-VKQ-3 (one enrolled 70814-token prompt): accepted 96 / drafted 121 = 79.34 %, delta 0 pp, 128 identical generated IDs; no population, speed or adoption claim. CPU-FA-VKQ-2: effect +1.84 % (16k) and +2.11 % (64k) against floors of 36.39 % and 4.11 %, both within floor, so no superiority.
- **Harness filings.** RTE-PFX2-QN-V3: no sibling reached the 90 % hit threshold. S4-OMEGA-PILOT-V2: FUTILITY, 1/16 complete pairs. B4k incomplete (140 dispatched / 4 ok); a diagnostic no-think successor cannot give a comparable baseline. Full G-S and online shadow remain open.

Sources: [claim-path design](../docs/design/gpu-serving-p25g-claim-path-20261104.md) · [GPU serving tie-in](../progress/2026-11/2026-11-04-handoff-gpu-serving-tie-in.md) · [DF2](../progress/2026-11/2026-11-04-handoff-df2.md) · [slot-fabric residency](../progress/2026-11/2026-11-04-handoff-heterogeneous-slot-fabric-residency.md) · [harness fixes](../progress/2026-11/2026-11-04-handoff-agentic-serving-harness-fixes.md)

## Compiled Update — 2026-11-05 (INF-22 findings, main-inf22)

- **P1-2 Stage-B (C1 saturation):** qwen36_q8_0 on `cpu-20261103-181483cfc-lbt`, one session with placement PASS. Aggregate decode was C1 np16 87.5 tok/s against C1b (halves) np16 60.5 (0.69); at np8 the halves reach 0.94. **The halves lose at every concurrency tested.** One full-machine interleaved server saturates at about 84-88 tok/s. The earlier 11-03 C1b np16 99.2 did not reproduce and is withdrawn. Grade: INDICATIVE, single rep. Source: [mi210-serving-program.md:148](../handoffs/completed/mi210-serving-program.md), `/mnt/raid0/llm/tmp/p12-e5-stageb-20261103/out/RESULT.json`.
- **M4 SRPF:** folded in default-OFF. The M4-SRPF-ENABLE trigger has **not fired**. Over `serving_calls.jsonl` (195 calls, 10-03..11-02), architect_critic's pre-dispatch wait peaked at 187 ms (TTFT median 715 ms). Frontdoor's TTFT median was 2.0 s, and its 45-49 s outliers were the request's own prompt_ms, not queueing. Source: [kernel-champion-and-promotion.md:4802-4804](../handoffs/active/kernel-champion-and-promotion.md).

## Compiled Update — 2026-11-05 (operator-adhoc-ops wrap-up 3): GPU exclusivity and keeper friction

- **A CPU-lane row can breach GPU exclusivity.** The 11-05 foreign-VRAM breach came from the STT5 baseline: it was booked on a CPU quarter but ran a HIP `whisper-cli` every ~7 s without the GPU token. A row's declared device is taken on faith unless the engine hides the device from tokenless rows (ROCR/HIP_VISIBLE_DEVICES) and a breach detector watches; both are now filed (ENGINE-GPU-FENCE, CS-8.STT5-DEVICE-DECLARE).
- **Most manual keeper work traces to three structural gaps** (keeper friction review): declared shape is never checked against actual use, people-side liveness (filing owner, alarm route) is assumed, and rows lack lifecycle verbs (withdraw/supersede). The class fix (evidence contract, packing, GPU token for all GPU users, 2-sample foreign-VRAM gate, smoke PASS terminal) cut the day-replay idle GPU-h from 8.87 to 7.34; idle quarter-hours stayed flat at ~2.0.
- **Disk floor is a shared stop condition**: the 150 GiB floor stopped three unrelated rows at 13:17Z; requeues now declare `budget_gib`.

Sources: [progress](../progress/2026-11/2026-11-05-operator-adhoc-ops-20261105.md) · [keeper friction review](../docs/reports/coordination/keeper-friction-review-20261105.md)

## Compiled Update — 2026-11-05 (operator wiki sweep 3, main-inf22): vLLM vs llama.cpp split, port-not-switch, rowflow2

**Confidence: verified** for the filed measurements (Qwen3-4B-Instruct-2507 proxy, C6 `729599d69`); decision items are operator rulings.

- **The engine comparison splits by phase, not by winner.** At matched bf16 vLLM wins decode (1.26x np1, 1.43x np4) and prefill (3.3-3.4x). At the precision we actually serve (C6 Q8_0 vs vLLM INT8 W8A8), **C6 wins decode on both devices** (GPU 1.47x np1 / 1.18x np4; one CPU quarter 2.06x / 1.98x) and vLLM wins prefill only (GPU 3.07x at 2k / 3.25x at 8k; CPU 2.92x / 3.16x). Source: [findings](../docs/reference/mi210-serving-program-findings-20261105.md).
- **Operator ruling (2026-11-05): port the prefill techniques into llama.cpp, do not switch engines.** vLLM 0.33 cannot load the production GGUFs (no `qwen4exp` implementation for Q38FN; the GGUF plugin lacks `qwen35`/`qwen35moe`), and on gfx90a its only working 8-bit path is the Triton int8 scaled-mm (no FP8 kernel, AITER not built for gfx90a). The port rows are AK-CPU-INT8-PREFILL (CPU) and AK-ASM-H5-PORT (GPU); see [hardware-optimization](hardware-optimization.md).
- **Prefill offload recipe for a CPU-served model:** Q38FN with `-ngl 0 -ub 2048` + `GGML_CUDA_NO_PINNED=1` gave 2.61x (8k) / 2.87x (32k) TTFT at 1.05x idle TPOT (NPD1-STEP5); flash attention stays on the CPU in this mode because the scheduler's op offload skips FLASH_ATTN_EXT.
- **Decode-aware prefill budget (KVU-16g-2) is REJECTED as configured**, see [kv-cache](kv-cache.md); re-tune rides KVU-16g-3.
- **P3 tenant questions stay decision packages.** The P3-5 bake-off arm selection (the Qwen3.6-27B stock/FF artifacts were deleted; the served Qwen3.8-27B is an incumbent, not an operator-selected arm) and the P3-4 native-MTP vs DFlash2 design (design-only, same full candidate binary, pre-registered manifest, separate mode-switch arm, no inferred switch cost from old logs) authorize no compute. Sources: [P3-5 package](../docs/design/gpu-serving-p3-5-arm-selection.md) · [P3-4 design](../docs/design/gpu-serving-mtp-dflash-ab.md) · [MI210 decision package](../docs/design/backlog-refactor-2026-11/decision-packages/mi210-serving-program.md).
- **rowflow2 (operator: "freeze current + build rowflow2").** `rowflow.py`, `publish_row.py` and `filler_run15.sh` are frozen at `9218dffd1` (deploy refuses without `--emergency`). The replacement keeper has tokens `c0..c95` (SMT siblings follow their core), a smoke lane on c20-23 never granted to rows, 8 tunables, strict (rank, published_at, id) admission and no inference from job text. **Backfilling replaced the daily hold budget**: the top waiting row computes its earliest feasible start and a lower row takes held tokens only if it ends by then. **Timing rows hold their SMT siblings**; cores 88-95 have siblings 184-191 (the MI210 host lane), so a timing CPU row may use them only with an exclusive GPU, which stops a q3 timing run from sharing cores with a GPU reload's host threads (origin: iqk-q8-prefill-ab-r6). It runs read-only in shadow before cutover. Sources: [rowflow2 design](../docs/design/rowflow2-20261105.md) · [keeper friction review](../docs/reports/coordination/keeper-friction-review-20261105.md) · [compute fillers guide](../docs/guides/agent-workflows/compute-fillers.md).
- **Process lessons:** CPU rows must not open the GPU (keeper GPU fence); GPU timing rows need a quiet-device check before and during; a timing quarter includes its SMT siblings.

Sources: [MI210 serving program (completed)](../handoffs/completed/mi210-serving-program.md) · [findings](../docs/reference/mi210-serving-program-findings-20261105.md) · [MI300-to-MI210 portability](../artifacts/analysis/mi300-to-mi210-portability-20261105.md) · [stack lifecycle program](../handoffs/active/stack-lifecycle-program.md)

## Compiled Update — 2026-11-05 (operator /wrap-up 5, operator-adhoc-ops-20261105): keeper grant loop, GPU rank rule, q3 narrowing, C6 MMVQ

**Confidence: verified** for test counts and filed verdicts; rules marked operator are rulings.

- **A STOP file present before start can make the keeper re-grant forever.** The armed launcher saw `oracle-build.STOP`, released the grant and exited without `.ended`/`.complete`; frozen rowflow did not count that exit as an arming failure, so `allocate` re-granted `lsa-oracle-reference-build-f6dddb7-20261104` every 120 s (~1166 grants). Row withdrawn; rowflow2 must skip a row whose resolved stop file exists at grant time (fixture box ROWFLOW2-STOP-PRESENT-FIXTURE; design note 5fc9f5379).
- **rowflow2 holds: plain backfill-if-fits, no hold budget** (operator: the daily budget was overengineering; 59f09b81e replaced 3ee751108's budget, kept its SMT-sibling and timing-row rules). rowflow2 runs in shadow beside frozen rowflow (deploy freeze enforced, d40bb65bb).
- **Rank ties let a GPU correctness suite starve timing rows**: suites held the GPU exclusively at ~2% busy. Rule: a GPU correctness suite ranks strictly above every waiting GPU timing row and >=60 (e555b6211).
- **gpu-q3 narrowing (operator emergency deploy):** a GPU timing grant holds gpu-quiet + cores 88-95 + threads 184-191, never 72-87, so CPU rows keep the rest of q3 (9b69b7131; 308 unit + 34 replay tests, old-rule negative control fails as required).
- **C6 q4_K MMVQ fix qualifies by storing the q8 block's integer sum once at quantization** (llama.cpp 9e9d7f291): 0 failures, unsupported set a subset of C5's, n=1-4 within +5% of C6; the n=8 secondary clause vs f9f872ebc is non-gating by operator ruling.
- **C6 no-prefetch mmap knob is proven by a syscall witness, not residency:** the CPU loader touches every page, so cold-cache residency (r3) cannot separate arms; an LD_PRELOAD MAP_POPULATE shim (r4) did.
- **HIP FA f16 head sizes 192/320/512/576 are unsupported outside the GQA-optimised path and SHELVED** ([hip-fa-unsupported-shapes](../docs/reference/hip-fa-unsupported-shapes.md); fix parked on `experimental/c6-hip-fa-f16-hs-20261105`). Qwen3.6-35B-A3B (hs 256, GQA 8) is unaffected; new-model and change-topology now check it.

Sources: [progress](../progress/2026-11/2026-11-05-operator-adhoc-ops-20261105.md) · [q3 narrow](../progress/2026-11/2026-11-05-rowflow-gpu-q3-narrow.md) · [rowflow2 design](../docs/design/rowflow2-20261105.md) · [engineering hygiene backlog](../handoffs/active/engineering-hygiene-backlog.md)

## Compiled update — 2026-11-06 (intake-quant-compiler-20261106): continual compilation and shared-GPU measurement

- **Together Compiler's transferable mechanism is setup amortisation, not candidate generation.** A persistent engine loads once and hot-reloads candidate forward passes; the paper's own numbers reproduce our pathology (build 75.7% / measured 3.9% of an iteration), and its tiering already exists locally at finer scope (intake-2643).
- **Its keep gate is weaker than ours**: no repeats stated, "until budget", one-line verification, rollback only at pointer teardown. Do not adopt it (intake-2643).
- **KREX's premise does not hold on this host.** The GPU is already exclusive by grant; with a 3.90% p95 tail, independent arms imply a 5.52% floor at which a true 3% win is unresolvable. The reusable parts are declaring a timing region and treating p95 as a gate input (intake-2647#record).
- **Kerncap is a fixture generator, not a gate**: gfx90a is in scope, but adoption is gated on ROCm >= 7.0 and it cannot sit at the trust boundary (intake-2649).
- **Filed work**: `CHURN-WARM-1`, `KEEP-TAIL-1`, `AK-SETUP-1/2` in [coordination-and-churn-pipeline.md](../handoffs/active/coordination-and-churn-pipeline.md), [kernel-champion-and-promotion.md](../handoffs/active/kernel-champion-and-promotion.md), [autokernel-loop.md](../handoffs/active/autokernel-loop.md).

Sources: [TKCC dive](../research/deep-dives/quant-compiler-20261106/tkcc.md) · [KREX dive](../research/deep-dives/quant-compiler-20261106/krex.md) · [Kerncap dive](../research/deep-dives/quant-compiler-20261106/kerncap.md) · [vendor post](../research/deep-dives/quant-compiler-20261106/together-blog.md)

## Compiled Update — 2026-11-07 (operator wiki sweep, operator-adhoc-ops-20261105): keeper batches, job templates, hook guards, MI210 window protocol

- **Keeper emergency deploys (live)**: cc5277b53 (unpark lineage, NEEDS-OWNER, rank across the smoke queue, multi-stage smoke stop, 1 s VRAM + KFD evidence), 4646e1a3c (smoke-queue rank, no silent drop), 15804eaf5 (multi-quarter books width; GPU-row width_justification limited to q0-q2). Committed but not yet deployed: ec6aba4b1 (CPU multi-quarter never books q3) and the Pass-5 batch d9c9e95e5 (alarm path fix that had dropped 87 escalations, `underused()` skips the GPU, transition-only IDLE-HELD logging, dead lends/coexist code deleted, wrapper v13). A drain watcher deploys origin/main when `grants/` empties; the wrapper swap needs operator approval.
- **Job templates**: 74ec1e3aa defaults thread env to the job's CPU affinity; 27d2c704e added mkdir/rm and `max_file_mib` but broke pid identity by forking, so a pid-keyed observer saw the wrong process; f546a71db restored `exec`. A wrapper that forks changes which pid every liveness and kill check sees; keep `exec`.
- **Hook guards**: a hook now refuses `git worktree repair`, `prune`, `gc` and `maintenance run` by resolving the repository through the git common dir (b1a763a6a, befd08c2b, c3efeb6a7), and a health check alarms on `core.bare=true`. The flag flipped twice on 2026-11-06 with no identified writer; a capture watcher is armed.
- **Test isolation**: a coordination test spawned real Codex sessions (`h-kernel-champion`, `h-kv-cache`); f90099cc4 stubs tmux and codex in the suite.
- **MI210 window protocol** (`mi210-window-protocol.md`): the stack owner opens a window with `gpu_window_executor open`, the requester runs only inside it under gpu-quiet EXCLUSIVE, and restore refuses while the device is busy. Manual `gpu_window park` frees nothing. AK-requested windows stay NACKed until a third review of research `d6b1a5ac` (F4/F5/F6) merges; `rowflow2.publish` now refuses a row whose job needs a GPU-quiet lock unless it declares `gpu: exclusive`.

### Source References (2026-11-07 operator-adhoc-ops-20261105 sweep)
- `progress/2026-11/2026-11-07-operator-adhoc-ops-20261105.md`, `docs/guides/agent-workflows/mi210-window-protocol.md`, `handoffs/active/engineering-hygiene-backlog.md`

## Compiled Update — 2026-11-07 (operator wiki sweep, main-inf22): watcher re-arm, C7-local smoke fixes, splits and owners

- **Re-arm the completion watcher after every event.** One watcher was not re-armed after 01:22 on 11-07, so two row failures (02:05 and 23:03) went unnoticed and left the GPU idle for ~6 GPU-h.
- **Do not `run_direct` while a row is grantable.** Publish the row and let the keeper grant it (`docs/guides/agent-workflows/compute-fillers.md`).
- **C7-local smoke fixes:**
  - The prompt build moved outside the preflight guard.
  - The smoke marker is now fresh.
  - The Q38FN load at 4 cores takes ~21 min, which needs a longer timeout.
  - The port-owner check walks descendants, because a job_fence fork (`27d2c704e`, reverted to exec in `f546a71db`) broke the direct-pid check.
- **Handoff governance (operator 2026-11-07):**
  - Split a handoff only when justified or indispensable.
  - No owner is never a reason to decline; adopt the box instead.

  Both rules are in `docs/guides/agent-workflows/handoff-index-authoring.md` as rules 5–6.
- **sed hazard:** with an empty `L`, `sed -i "${L}a"` appends after every line. See `docs/reference/agent-config/INCIDENT_LOG.md`, INC-20261107-sed-empty-line-number.

## Compiled Update — 2026-11-07 (execution-provider paths and omission evidence)

- **Foundry Local is ONNX-only, single-user, no batching, and ships no ROCm EP** - but its runtime enumerates an AMDGPU umbrella and ORT-GenAI 0.19 can route it to MIGraphX/HIP. The path to gfx90a is a plugin build, not a wall: RTG-EP-1 probes it and prices the Linux EP-selection port.
- **"Automatic acceleration" is auto-detect plus explicit acquire.** Catalog queries are filtered by already-registered execution providers, so an app that skips `DownloadAndRegisterEps` silently resolves CPU variants. Variant selection is device-tier order plus cached-first, never measured throughput.
- **A skipped call needs a denominator, not just a guard.** vCache's bound is on the cache's aggregate output (bought by exploring), not on individual skips; per-hit error is roughly delta/hit-rate (~2.2% at their 1% bound). Omission certificates can be identity receipts or rate-tau audited populations, never statistical claims without an audited denominator.
- **Filed work**: RTG-EP-1, RTG-VAR-1/2 in [routing-program.md](../handoffs/active/routing-program.md); UFH-TE-3 in [harness-program.md](../handoffs/active/harness-program.md).

Sources: [Foundry Local dive](../research/deep-dives/harness-inference-20261106/intake-2651.md) · [vCache dive](../research/deep-dives/harness-inference-20261106/intake-2661.md)

## Compiled Update — 2026-11-09 (evening: backup retention policy, supervisor re-pin closure)

**Confidence: verified** (progress note, incident record, installed runbook text); the pin-closure rule is inferred from one incident.

- **Host backup policy, and why retention is mirror-gated.** Installed in daniele's crontab (never root's): 04:00 `backup-claude-sessions.sh` keeps 2 ai-sessions archives (mirror-gated) and 3 opencode copies per store (epyc, host-daniele, twyne); 04:45 `backup_loop_state.sh` runs with `LARGE_DB_POLICY=weekly`, a `findmnt` mount guard, a single-instance lock, and refuses root. `backup_retention.py` runs only when tar exits <=1, only against the exact `--expect` archive, and deletes only files verified present on the mounted mirror, so a failed or unmounted mirror can never cause the last good copy to be pruned. The first host handoff had unsafe retention, wrong crontab owner and restore-test parsing errors that the host owner corrected; the restore test then passed (24 DBs, chain_ok).
- **A re-pin must carry the pinned scripts' full dependency closure.** The 13:02 re-pin of the hub supervisor to `2c62d9458` omitted `observer_guard.sh` and `env.sh`, which pinned scripts source; every supervisor pass failed and the served view froze until the third install at 14:28 (`e4668444c`). A pin list names files, not what they source: compute the closure (sourced files and invoked helpers) before installing, and verify the first pass after the install.

Sources: [workspace-f2 progress 2026-11-09](../progress/2026-11/2026-11-09-workspace-f2.md) · [kernel-store incident 2026-11-03](../docs/reference/kernel-store-incident-20261103.md) · [backup retention runbook](../scripts/backup/README-retention.txt)

## Compiled Update — 2026-11-09 (night: keeper dry-run failure shapes)

**Confidence: verified** (dry-run FAIL records and progress notes); the fixes are proposals.

- **The keeper job environment has no `ss`.** Any job that waits on `ss` or the shared `fl_wait_own_port` helper burns its 900 s first-progress window and ends rc 7; the REPL-preview comparator uses an own-port proof from `/proc` instead, and other rows using the shared helper are exposed.
- **A row whose first record is non-numeric can fail its dry run while healthy.** The SLIDERS phase-0 job started its 30B server and passed preflight in 19 s but wrote only identity and preflight records inside the 1,500 s limit, so the row was terminated and unpublished with no measurement; the job must write a numeric record early or declare a unit key.
- **A port already listening is a refusal, not a retry**: the REPL-preview r3 dry run stopped in 10 s on a held port by design.

Sources: [apr2 prep-memrout progress](../progress/2026-11/2026-11-09-apr2-prep-memrout.md) · [knowledge-pipelines SLIDERS box](../handoffs/active/knowledge-pipelines.md) · [memory-program D-RI-PREVIEW-1.1 box](../handoffs/active/memory-program.md)


## Compiled Update - 2026-11-17: keeper fixes, MI210 eval-lane fleet design, window protocol
Sources: `docs/design/rowflow2-20261105.md`, `docs/design/mi210-eval-lane-fleet-20261111.md`, `docs/guides/agent-workflows/mi210-window-protocol.md`, `docs/guides/agent-workflows/backlog-churn-flow.md`, `docs/guides/agent-workflows/backlog-churn-runbook.md`, `progress/2026-11/2026-11-11-pipeline-mgmt.md`, `progress/2026-11/2026-11-15-pipeline-mgmt.md`.

- **Why the host idled on 11-12/11-13.** Thin published supply plus a queue_status view that classified rows with its own predicates, not the keeper's; fixed by using rowflow `status()`/`runnable()` (`958eb6556`) and by IDLE-WHY listing every blocked row (`f138b95ab`).
- **Keeper fixes live (each with an operator ack).** Drain backfill capped at the deadline (CPU and GPU lanes); a cap-cut row requeues under its own id without needing the `.grant` file; Docker container PIDs are attributed to their row; no pocket smoke during a quiet-host drain and no quiet-host grant while a smoke is live; publish_row refreshes the hub view first; smoke-complete fix live in the deployed rowflow.
- **rowflow2 model.** Tokens c0..c95 with SMT siblings, a fixed smoke lane carved out of every expansion, strict (rank, published_at, id) admission, IDLE-HELD release after 900 s, and a publish-time guard refusing a GPU-quiet-ancestor row unless it declares `gpu: exclusive`. `filler_run15.sh` stays frozen until cutover.
- **MI210 eval-lane fleet (design only).** An eval-only `eval_batch` role on `mi210_0`, reached only by `force_role`, np 8 target / np 4 floor (np 8 rests on a proxy grid, so one confirming cell is a landing precondition), time-shared with serving because a VRAM partition is infeasible for any 27B-class model. Landing is a stack change at or after relaunch.
- **MI210 window protocol.** The stack owner opens/closes the window and reloads; the requester runs only inside it under gpu-quiet EXCLUSIVE; a watchdog restores serving with proof. The remaining gate is one real AK-requested window with receipts.
- **Lesson.** Containment hooks deny writes whose target is a `$VAR`; use literal absolute paths.

## Compiled Update - 2026-11-18 (wrap-up sweep, autokernel): v11 promotion HOLD, C13 llguidance timing gate, row-supply lessons

**Confidence: observation** (single-host rows; the llguidance gate numbers are descriptive with explicit noise bands).

- **v11 promotion is on an operator HOLD.** On 2026-11-18 the operator ruled that no v11 prep, gates, promotion rows or `v11-*` rows of any kind run until he ratifies a v11 promotion in writing, because champions are still accumulating (C14, C15 in flight). The hold is enforced in code: `operator_gate` makes unpark refuse the handoff and `publish_row` refuse `v11-` to `v14-` rows. The Codex v11 prep commits of that day were reverted on operator order, except the champion work (the C13 llguidance gates and evidence, the CH-17 diagnostics and a short list of earlier commits). The only permitted edit is appending a champion carry-in line when a champion lands.
- **Operator decisions of 2026-11-17 that the hold sits on.** Keep turn-1 grammar OFF and flip llguidance (D2); quality cap 4096 with truncation counts (D3); promote C13 and move CH-18 to v12 (D4); a build-preflight row only (D8). D6 and D7 stayed open in the decision queue. D1 (V6R-4b forward-port rule) was ratified.
- **llguidance costs nothing measurable on the CPU frontdoor path (V11-122, C13 `bda43aa17`).** Disabled-build versus enabled-build, three AB/BA/AB pairs on one 24-core quarter: pp512 median -0.303% against a repeat-noise band of 2.78%, tg128 -0.627% against 4.18%, no symmetric-futility trigger, verdict PASS. The matching GPU llguidance-disabled build also passed (exact C13 source and configuration, zero matcher strings, HIP retained). Native GPU timing is still pending (publisher readiness PASS at 11:47Z), so the combined V11-122 gate stays open.
- **Drafter selection now needs receipts before a promotion package is accepted (CH-17).** The packaging check fails closed unless role and eligible-choice coverage is complete, topology, registry and priors are pinned, the candidate identity is sealed, and each selected choice carries passing evidence; failed alternatives stay as reviewable rejection evidence. The tooling passed 160 publisher fixtures including 29 CH-17 controls and survives the hold as champion work.
- **Row supply keeps the GPU busy only if rank and thread literals are right (2026-11-17/18 lessons).** rowflow derives thread counts only from launcher literals (`-t N` or `OMP_NUM_THREADS=N`), never from a spec's `declared_threads`. A high-rank multi-quarter or whole-host row whose quarters are held for hours makes the keeper drain and idle the GPU and q3; two rows were withdrawn and republished at rank 110 for this. `queue_status` "gpu-quiet=0% IDLE-HELD" reads the reservation, not the device, so check `rocm-smi`. A controller-in-GPU-grant flock self-deadlock was fixed (`e8d969919`).
- **Build and run-environment hazards found in rows.** Row servers run inside a Landlock write fence (`out/servers`), so a profiler output path outside it is denied after the data was collected (q38p1-c13 r3). Builds from `git archive` need a seeded offline UI dist or they die on the llama-ui-assets download. Residency samplers must poll every 100-200 ms for processes that live about 1 s. A futility verdict must name its offenders, because an empty offender list is a classifier defect.

### Source References (2026-11-18, autokernel sweep)
- [v11-promotion-checklist handoff](../handoffs/active/v11-promotion-checklist.md) - the HOLD and the revert record
- [v11 handoff progress 2026-11-18](../progress/2026-11/2026-11-18-handoff-v11-promotion-checklist.md) - llguidance gate verdicts, CH-17 receipts
- [v11 handoff progress 2026-11-17](../progress/2026-11/2026-11-17-handoff-v11-promotion-checklist.md) - resident-calibration tooling before the hold
- [autokernel progress 2026-11-17](../progress/2026-11/2026-11-17-autokernel.md) - operator decisions D1-D8, row hygiene
- [compute-fillers guide](../docs/guides/agent-workflows/compute-fillers.md) - lessons from 2026-11-17/18

### Compiled Update — 2026-11-24 (operator wiki sweep, autokernel slice): Inkling expert streaming, official sampling, serving-state caveats

- **Atomic Engine (Inkling 2 Mini).** Memory-budgeted expert streaming is real (CPU and Metal executors) but the 105.71 tok/s headline is confounded: the stock arm has no drafter and the prompt is a doubled file continued raw with ignore_eos, so it is an upper bound. A GGUF DSpark drafter (504 MB) is published, correcting INK2-PORT-2c. The card reports DSpark on one A100 at +35.0% (46.4 to 62.7 tok/s, acceptance 44.9%) with drafter-on output diverging from drafter-off ([dive](../research/deep-dives/intake-2863/atomic-engine-inkling2-mini.md), [stage 2b](../research/deep-dives/intake-2863/stage2b-pr31233-and-atomicchat-card.md)). Our host holds the whole model in RAM or HBM, so streaming is not a current need.
- **Official sampling.** An audit found no served role ran at vendor sampling (registry temperatures 0.0-0.3, backend hardcoded top_k 40, repetition 1.1, min_p 0.05); the package was signed and applied and canonical recipes now use official sampling. Offline check passed for every role except vision_escalation; serving proof is blocked on the stack being down by operator choice ([progress](../progress/2026-11/2026-11-24-autokernel.md)).
- **Serving caveat.** No served-config C21-vs-C18 speed number exists: every speed visit is greedy np1, and the C21 A3B served gate has not run ([progress](../progress/2026-11/2026-11-24-autokernel.md)).
- **Cost model form.** Cache-aware compression crossover on reuse fraction transfers only re-expressed in seconds; every API dollar figure is non-transferable (intake-2902#record).

#### Source References (2026-11-24, operator wiki sweep, autokernel slice)
- [Atomic Engine dive](../research/deep-dives/intake-2863/atomic-engine-inkling2-mini.md), [stage 2b](../research/deep-dives/intake-2863/stage2b-pr31233-and-atomicchat-card.md), [progress 2026-11-24](../progress/2026-11/2026-11-24-autokernel.md)
- [cachecomp dive](../research/deep-dives/intake-ak-1124/intake-2902-cachecomp.md), [digest 2863-2866](../research/deep-dives/intake-digests/2026-11-24-ids-2863-2866.md), [v11 manifest](../docs/reference/kernel-manifests/llama-v11-manifest.md)

### Compiled Update — 2026-11-25 (operator wiki sweep, second pass): served 27B step idle, small-op fusion, np4 burst floor
**Confidence: verified** (filed RESULT.json rows; the device-handoff gate is explicitly inconclusive)
- Served idle decomposition: the 15-16.5 ms/step "idle" in the served 27B profile is mostly one stall per request (context checkpoint 2, 189.65 MiB, 0.92-0.98 s) counted in prompt eval, not ms/round; steady-state idle is 3.2 ms/step (OFF) and 4.0 (ON). Intra-verify-forward idle is 0.003 ms/step, so launch overhead is hidden and HIP graph capture cannot recover idle. API-trace row r2 (ATTRIBUTION_COMPLETE, 152 steps, 771,562 HIP calls): boundary gaps target->drafter 1.69 ms, drafter->target 1.28 ms, drafter->drafter 0.65 ms; hipStreamSynchronize 14,907 ms over 14,828 calls ([source](../handoffs/active/rocm-kernel-authoring.md)).
- The checkpoint copy hypothesis was refuted by measurement: the pinned-buffer gate row `ak-c22-ckpt-copy-gate-gpu-20261125-r2` found the copy is 19 ms, not the cause of the stall ([source](../handoffs/active/rocm-kernel-authoring.md)).
- Small-op fusion (Q8-SERVED-SMALLOP-FUSE-1) is the first served-step lever to KEEP from this analysis: ALL (F1 conv-state snapshot copy batching + G1 add+rms_norm + G3 GDN gate) 1.0312x ms/round (CI 1.0239-1.0385, 8 scored blocks; saved 1.41 of 2.4 predicted ms/round), F1 alone 1.0114x (CI 1.0029-1.0200); KLD 0.000385 vs A/A 0.000492; queued for the next champion fold, not folded. A round-2 (concat-flat, DFlash2 conv) is built and unmeasured ([source](../handoffs/active/rocm-kernel-authoring.md)).
- Device-resident DFlash2 handoff (dev-select + dev-inject) gate r6 was FUTILITY_HARNESS_WITNESS: the draft-off arm leaked the knob witness, so no speedup was scored; identity mismatches (2/4 and 1/4 prompts) were traced by an A/A diagnostic to drafter nondeterminism across a second in-process context rather than inject. Single-knob effect ~1.2-1.6% is near the MDE 2.0% at N=8; verdict open ([source](../handoffs/active/rocm-kernel-authoring.md)).
- np4 burst floor: `ak-27b-served-np4-floor-gpu-20261124` (4 simultaneous cold 3.8k prompts, 384 output tokens, fresh server per launch) calibrated pair sd 0.080, 1-pair floor 15.6%, 24-pair floor 3.37%; 29.7 tok/s aggregate including prefill, ~15.9 tok/s per slot, 3.73 tokens per verify step. It is labelled WORST-CASE BURST, not a serving speed (single-stream T 1.0 is 96.6 tok/s on the served recipe, 118-122 on f16/ub2048). The batch sweep at np4 bursts found B2048 vs B512 per-slot decode 22.5 vs 17.9 tok/s but ITL p95 during concurrent prefill 4.39 vs 1.27 s, so a measured crossover replaces the operator's p95 break-even estimate ([source](../handoffs/active/autokernel-akx-program.md)).
- AutoKernel manipulation surface now includes serving-recipe knobs (AK-SURFACE-SERVING-1, ticked 2026-11-25): schema over registry serving_shape (-b/-ub, -np, --kv-unified, -ctxcp, --cache-ram, draft n-max), an actuator that renders argv (never hand-typed), a screening evaluator with fit-memory / ITL / correctness guards, and a `serving-knob` seed kind. Live use still needs the loop owner to install the seed ([source](../handoffs/active/autokernel-loop.md)).

#### Source References (2026-11-25, operator wiki sweep, second pass)
- [rocm-kernel-authoring](../handoffs/active/rocm-kernel-authoring.md) — Q8-SERVED-IDLE/CKPT/DEV-SELECT/DEV-INJECT/SMALLOP boxes
- [autokernel-akx-program](../handoffs/active/autokernel-akx-program.md) — W1-burst floor and ub-sweep origin notes
- [autokernel-loop](../handoffs/active/autokernel-loop.md) — AK-SURFACE-SERVING-1

### Compiled Update (2026-12-29, intake-20261229-arch-review)

- **Serving inputs and regime switches (P3/M3).** InfraMind combines live queue depth, latency and KV-cell pressure with a workflow deadline. Dyserve admits switches for undispatched work only, with dominant-model load checks, hysteresis, minimum dwell and a quality-drop cap. M3 tracks the PuLP/CBC materialized-DAG ILP over model/role and verifier assignments with precedence and makespan constraints. Revisit it when workflows with at least four concurrent DAG nodes exceed 10% of traffic and per-call utility leaves over a 5% makespan gap. (`intake-5052`, `intake-5054`)
- **Contended deployment choices (P4/P6).** BOute expresses model routing as load fractions and motivates a measured role-by-tier P95 concurrency table to price queueing. Aragog scopes live latency comparisons to an accuracy-equivalent set, with a static-prior baseline to quantify the value of per-call adaptation. (`intake-5053`, `intake-5071`)
- **Priority and run-ahead (P7/P8).** Kairos prioritizes workflows using remaining latency and projects KV growth in 0.5-second slots for admission. Sherlock places verifiers under a fixed budget and estimates whether bounded downstream run-ahead can repay expected rollback waste. Both local CPU closures delivered replay tooling. (`intake-5072`, `intake-5070`)
- **Retained causal pooling (M2).** Rayline's experimental vLLM patch at `dca0ed16e5` retains incremental pooling state with per-input gather and reconstruction fallback. Revisit with a compatible local encoder if repeat scoring exceeds 15 ms p50 or 5% of request latency in ARC shadow telemetry. (`intake-5069`)

#### Source References (2026-12-29, intake-20261229-arch-review)

- [Stage 3 plan and monitor triggers](../research/deep-dives/intake-20261229-arch-review/stage3-plan.md)
- [Architecture review intake digest](../research/deep-dives/intake-digests/2026-12-29-ids-5052-5073.md)
- [Rayline semantic-router and vLLM deep dive](../research/deep-dives/intake-20261229-arch-review/w1_rayline_sr_vllm.md)

### Compiled Update (2027-01-01, Dec 30-Jan 1 intakes: intake-5074..5285)

- **Tundra v0.3.0/v0.3.1.** SERVING.md describes disjoint CPU core sets aligned with PCIe topology and continuous per-request `lora_scales` for routed experts. The experimental validation pairs these with v0.3.1 partial expert residency and DFlash2 parity checks. (`intake-5202`, `intake-5209`, `intake-5267`, `intake-5268`)
- **High-interactivity serving.** Dec 30 re-encountered BitsEvolve as existing prior art. The same intake’s nanoattention review covers dispatch fusion and ragged speculative batches for latency-sensitive serving. (`intake-5085`)
- **Unified v14.2.4 staging.** Jan 1 staged `63c1480801` for Dual-MI210 and Cool-48T, incorporating the safety, radix top-k and checkpoint fold-ins. CPU and GPU smoke checks passed, and the staged release awaited the production symlink flip. (`intake-5212`, `intake-5241`, `intake-5258`, `intake-5280`)
- **Interax local serving swap.** S3 landed the A2A adapter and local provider contract for llama-server, whisper.cpp or TinyASR, and qwentts.cpp or Kokoro, with full-snapshot SSE reconnect and an ASR preflight. (`intake-5225`, `intake-5226`, `intake-5227`, `intake-5273`)

#### Source References (2027-01-01, Dec 30-Jan 1 intakes)

- [Dec 30 Stage 3 plan](../research/deep-dives/intake-20261230-dec30/stage3-plan.md)
- [Dec 30 intake digest](../research/deep-dives/intake-digests/2026-12-30-ids-5074-5147.md)
- [Dec 31 Stage 3 plan](../research/deep-dives/intake-20261231-dec31/stage3-plan.md)
- [Dec 31 intake digest](../research/deep-dives/intake-digests/2026-12-31-ids-5148-5201.md)
- [Jan 1 Stage 3 plan](../research/deep-dives/intake-20270101-jan01/stage3-plan.md)
- [Jan 1 intake digest](../research/deep-dives/intake-digests/2027-01-01-ids-5202-5285.md)
- [Jan 1 research intake progress](../progress/2027-01/2027-01-01-research-intake.md)
- [Jan 1 S3 closeouts](../progress/2027-01/2027-01-01-antigravity-s3-orch.md)
- [Jan 1 GPU staging](../progress/2027-01/2027-01-01-s1.md)
- [Jan 1 CPU staging](../progress/2027-01/2027-01-01-s2-cpu-v14.2.4-stage.md)
