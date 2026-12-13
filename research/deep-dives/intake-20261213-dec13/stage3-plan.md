# Research Intake Stage-3 Plan — Dec 13, 2026 Morning Brief

> [!NOTE]
> **Pre-Approval Validation:** `validate_intake.sh --plan-file ... --session-file ...` **PASS (`EXIT=0`)** — `OK: Taxonomy valid, 4003 index entries validated`, `111/111` `dive-verified` raw anchors cryptographically verified (`anchor_mark: found=true`), `format_version: 2`, `0` handoff writes.

- **Lane head:** `b804b1e970e5852ecff83e37da81f34e9f800062` (production champion `v13.1@b50185a54`)
- **Coverage:** 30 submitted sources -> `1` dated re-encounter (`intake-1979`) + `29` new entries (`intake-3977..intake-4005`) + `2` Stage-2b Wave-1 expansions (`intake-4006` `magnitude.dev/benchmarks`, `intake-4007` `LExI` `arXiv:2509.02753v1`; `Windowed-MTP` `2607.21535` & `SpecLA` `2607.16673` deduped to existing `intake-2739` / `intake-2709`).
- **Verification:** `27/31` new entries `dive-verified` (`111/111` raw anchors cryptographically verified via `validate_intake.sh --check-anchors --write-marks`, exit `0`); `4` entries remain honestly `stage1-unverified` (`intake-3989` arXiv native HTML 404 / ar5iv-only per SKILL.md §4, `intake-3992` inline Magnitude, `intake-3999` `nace.ai` HTTP 429 Vercel Security Checkpoint, `intake-4001` inline Drex Heatmap) — **zero numbers quoted from unverified entries**.
- **Subagent fan-out:** `2× Opus` (`d01`, `d04`), `6× Sonnet` (`d03`, `d06`, `d07`, `d08`, `w1a`, `w1b`), `1× Codex Sol` (`d02`), `1× Codex Terra` (`d05`), `3× Haiku` (independent per-claim second-reader entailment audit across `115/115` anchors).
- **SC76 Second-Reader Audit (`115/115`):** `49 yes`, `61 partial`, `5 no` — `intake-3998` swapped `claim_index 1<->2` repaired before anchor verification; remaining 3 `no` flags (`intake-3985[2]`, `intake-4002[3]`, `intake-4007[3]`) stem from narrow quote spans and are NOT over-claimed in this plan.
- **Colab Training (`INF-89`):** `0` new Colab GPU-hours added (`7–16 G4-h` committed of `~200 G4-h`); `Inkling-2-Mini-Base` recorded as unqueued monitor (`M3`); Qwen4 LoRA-GRPO RL remains BLOCKED.

## Work packets

| Packet | Action | Owner |
|---|---|---|
| P1 | MoE token-alpha rescale (`LLAMA_MOE_TOKEN_ALPHA_KTRAIN`) + Qwen `n_expert_used_il` wiring & CPU/MI210 6-control screens | handoffs/active/cpu-decode-roofline-program.md |
| P2 | `v13.1` GPU/CPU kernel uplifts: HIP packed `table16` IQ4_XS/MXFP4 (`#34534`) + `1M/2M` RoPE FP64/Cody-Waite precision (`#34498`) | handoffs/active/kernel-champion-and-promotion.md |
| P3 | Long-context QSA bounded post-edit re-pool + boundary tests (`#34480`) & `np=8` shared-prefix checkpoint replay (`#34490`) | handoffs/active/kv-cache-program.md |
| P4 | Zen 5 CPU deciding screens: Linux GCC/Clang IQ2 AVX512-VNNI codegen (`#34472`) + V=248K `top_p` pre-filter vs OPT-83 (`#34538`) | handoffs/active/cpu-decode-roofline-program.md |
| P5 | Spec-decode confidence truncation screen (`ExLlamaV3 v1.7.3`) + read-only split-KV verify query-rotation hoist audit (`UltraQuant`) | handoffs/active/speculative-decoding.md |
| P6 | AutoKernel 5-rule MOAT wave64 static preflight guard (`-ffp-contract=fast` etc.) + bounded static inspection of Seismic AVX-512 lowering (`61035d0bb25b`) | handoffs/active/autokernel-akx-program.md |
| P7 | Non-inference harness/eval/memory: `.claude/skills` trigger eval + failure-trace regression promoter, Linux `userns+overlayfs+memfd` CoW candidate forks, and offline BM25F REPL retrieval arm | handoffs/active/eval-tower-program.md |
| M1 | Monitor DFlash2 SWA-ring acceptance flatness at >=128K/1M and `intake-2739` Windowed-MTP draft-KV cost | handoffs/active/speculative-decoding.md |
| M2 | Fold verified DeepInfra Drex Max v2 (`intake-4000`) into existing Bison-1 (`intake-3174`) M2 monitor | handoffs/active/routing-program.md |
| M3 | Record `Inkling-2-Mini-Base` as optional unqueued Colab research base (`0` new G4-h) | handoffs/active/colab-training-program.md |
| M4 | Dormant trigger-gated follow-ons (`k>k_train`, `OPT-83` AVX-512 `max-30`, LExI KLD allocator, warm KV scheduler, `#34490` eviction, Dec 15 Magnitude release, skill efficiency & judge verbosity controls) | handoffs/active/cpu-decode-roofline-program.md |
| K1 | Knowledge-only architectural, methodology, and supply-chain records (DS41F sigmoid router, `02-moe-optimization.md` overshoot caveat, EXL3 trellis table, acceptance-pinning, Unbound 21% empty-answer citation, Brier/ECE metric, Theory, Magnitude non-baseline caveat) | handoffs/active/harness-program.md |

## Proposed Handoff Boxes & Compiled Brief Specs (14 Boxes: 8 `[inference]`, 6 `[non-inference]`)

### `MOE-TOKEN-ALPHA-CPU-SCREEN-1` (P1 -> `handoffs/active/cpu-decode-roofline-program.md` / Track `moe-routing-tap-and-locality-measurement`)
- [ ] **MOE-TOKEN-ALPHA-CPU-SCREEN-1** [inference] Implement env-gated LLAMA_MOE_TOKEN_ALPHA_KTRAIN token-level routing mass rescale (alpha = sum(top-r)/sum(top-k_train), shared expert untouched, guarded OFF for Gemma4/l1+RMSNorm/norm_w=false/DeepSeek-sigmoid) in both build_moe_ffn and qwen4exp-fused.cpp plus wire existing hparams.n_expert_used_il(il) into qwen3moe/qwen35moe/qwen3next, and run a 6-control Zen 5 CPU screen at r in {4,6} (uniform and hand-set non-uniform array) on Qwen4-35B-A3B and Qwen3.8-Flash-Next measuring KLD vs A/A floor, Tool-JSON accuracy, and paired ABBA tg.
      · done when: Env-gated patch passes unit parity (alpha=1 at r=k_train), and Zen 5 CPU ABBA receipt logs KLD, Tool-JSON, and tg for r in {4,6} uniform + non-uniform vs stock k=8 with GO (>=1.10x tg at KLD<=0.005 & Tool-JSON drop<=2 pp) or DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261213-dec13/d01-watch-your-norms-token-alpha.md` `research/deep-dives/intake-20261213-dec13/w1b-lexi-layerwise-moe-budget.md`
- **Brief `--where`:** `llama.cpp:src/llama-graph.cpp::build_moe_ffn`, `llama.cpp:src/models/qwen4exp-fused.cpp`, `llama.cpp:src/models/qwen35moe.cpp`, `llama.cpp:src/models/qwen3next.cpp`
- **Brief `--approach`:** Add opt-in LLAMA_MOE_TOKEN_ALPHA_KTRAIN scaling routed sum only after top-r norm (excluding non-renormalizing/Gemma4/DeepSeek-sigmoid routers), mirror in qwen4exp-fused.cpp, wire existing n_expert_used_il(il) on Qwen MoE builders, and run paired Zen 5 KLD/Tool-JSON/tg screen.
- **Brief `--acceptance`:** Env-gated LLAMA_MOE_TOKEN_ALPHA_KTRAIN patch passes alpha=1 bit-exact unit parity on v13.1 and Zen 5 CPU 6-control receipt files GO (>=1.10x tg, KLD<=0.005, Tool-JSON drop<=2 pp) or DROP on Qwen4-35B-A3B and Q38FN.

### `MOE-TOKEN-ALPHA-MI210-FUSION-SCREEN-1` (P1 -> `handoffs/active/kernel-champion-and-promotion.md` / Track `autokernel-champion-aggregate`)
- [ ] **MOE-TOKEN-ALPHA-MI210-FUSION-SCREEN-1** [inference] Verify HIP topk-moe fusion still fires on MI210 gfx90a at r==k_train (zero regression OFF) and with LLAMA_MOE_TOKEN_ALPHA_KTRAIN ON, and run a bounded B=1/B=4 tg128 and KLD screen across k in {4,6,8,12,16} on Qwen4-35B-A3B-Q4_K_M.
      · done when: MI210 rocprofv3 fusion check confirms zero topk-moe fusion regression when OFF and paired ABBA receipt logs tg128 and KLD across k in {4,6,8,12,16} with GO/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261213-dec13/d01-watch-your-norms-token-alpha.md`
- **Brief `--where`:** `llama.cpp:src/llama-graph.cpp::build_moe_ffn`, `llama.cpp:src/models/qwen4exp-fused.cpp`
- **Brief `--approach`:** Check rocprofv3 kernel dispatch to confirm token-alpha multiply does not break HIP topk-moe fusion on gfx90a, then measure B=1/B=4 HBM2e bandwidth cost and KLD across k in {4,6,8,12,16}.
- **Brief `--acceptance`:** MI210 rocprofv3 confirms HIP topk-moe fusion intact at r==k_train and paired B=1/B=4 ABBA receipt records tg128 and KLD across k in {4,6,8,12,16} on Qwen4-35B-A3B-Q4_K_M.

### `HIP-TABLE16-IQ4XS-CONVERT-1` (P2 -> `handoffs/active/kernel-champion-and-promotion.md` / Track `autokernel-champion-aggregate`)
- [ ] **HIP-TABLE16-IQ4XS-CONVERT-1** [inference] Port upstream PR #34534 packed table16 lookups to v13.1 ggml/src/ggml-cuda/convert.cu (IQ4_NL/IQ4_XS/MXFP4) and getrows.cu (IQ4_NL, preserving unaligned-safe loads and BF16 fallback), verify test-backend-ops bit-exactness, rocprofv3 VGPR/load counts, and paired MI210 ABBA pp512/get_rows (GO >=2% with 0 spills, else DROP).
      · done when: Patch passes test-backend-ops bit-exactness on gfx90a with 0 spills and paired MI210 ABBA receipt records VGPR/load delta and pp512/get_rows speedup with GO/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261213-dec13/d02-llamacpp-kernel-prs.md`
- **Brief `--where`:** `llama.cpp:ggml/src/ggml-cuda/convert.cu`, `llama.cpp:ggml/src/ggml-cuda/getrows.cu`
- **Brief `--approach`:** Adapt PR #34534 packed 16-entry LUT lookups onto v13.1 convert.cu and IQ4_NL getrows.cu keeping unaligned-safe loads and BF16 fallback; certify TBO parity, 0 spills, and paired MI210 pp512/get_rows ABBA.
- **Brief `--acceptance`:** MI210 test-backend-ops passes with 0 spills and paired ABBA receipt reports VGPR/global-load delta and pp512/get_rows speedup (>=2% to GO, else DROP) plus separate estimate for IQ4_XS/MXFP4 GET_ROWS.

### `ROPE-1M-PHASE-PRECISION-1` (P2 -> `handoffs/active/long-context-program.md` / Track `yarn-context-extension-research`)
- [ ] **ROPE-1M-PHASE-PRECISION-1** [inference] Build an independent FP64 RoPE phase/rotation oracle at d1M and d2M, port PR #34498 CPU double RoPE phase generation (scalar/MRoPE/AVX512 cache/fused callers without narrowing), and compare native full-rate FP64 vs 72-bit Cody-Waite double-float RoPE on MI210 gfx90a (including fused callers) for 1M/2M KLD, NIAH parity, and kernel latency (<=1% overhead, 0 spills).
      · done when: Independent d1M/d2M FP64 oracle passes, CPU double RoPE + winning gfx90a variant (native FP64 vs Cody-Waite) pass TBO with 0 spills, and paired 1M/2M KLD + latency receipt files GO/DROP.
      · gate: none        · inputs: `research/deep-dives/intake-20261213-dec13/d02-llamacpp-kernel-prs.md`
- **Brief `--where`:** `llama.cpp:ggml/src/ggml-cuda/rope.cu`, `llama.cpp:ggml/src/ggml-cpu/ops.cpp`
- **Brief `--approach`:** Create standalone FP64 phase oracle at 1M/2M, adapt PR #34498 double phase on CPU paths, benchmark native full-rate FP64 vs Cody-Waite double-float on gfx90a RoPE + fused callers, and run 1M/2M KLD/NIAH parity.
- **Brief `--acceptance`:** d1M/d2M FP64 RoPE oracle verifies phase precision; CPU double path and winning gfx90a path (native FP64 vs Cody-Waite) pass TBO with 0 spills and <=1% latency delta on Qwen4-35B-A3B 1M/2M.

### `QSA-BOUNDED-REPOOL-1` (P3 -> `handoffs/active/kv-cache-program.md` / Track `kv-unified-stack-rollout`)
- [ ] **QSA-BOUNDED-REPOOL-1** [inference] Port PR #34480 bounded indexer re-pool after sequence remove/copy/restore onto v13.1 QSA (preserving idxk cache, stream isolation, and ordering), audit non-QSA row-list FA scratch reservation bytes with quantized/asymmetric KV, and add boundary unit/parity tests for 1/all/empty selected rows, chunk tails, and forced edit/re-pool equivalence.
      · done when: Bounded re-pool patch and 1/all/empty + chunk-tail + forced edit/re-pool tests pass on CPU and MI210 with idxk cache parity and non-QSA scratch reservation audit filed.
      · gate: none        · inputs: `research/deep-dives/intake-20261213-dec13/d02-llamacpp-kernel-prs.md`
- **Brief `--where`:** `llama.cpp:ggml/src/ggml-cuda/fattn-tile.cuh`, `llama.cpp:src/llama-graph.cpp`
- **Brief `--approach`:** Bound rebuilt-block gather/pool/norm/RoPE after seq remove/copy/restore without breaking idxk cache, audit non-QSA row-list reservation bytes, and land boundary + forced-edit equivalence tests.
- **Brief `--acceptance`:** v13.1 bounded QSA re-pool preserves idxk cache and stream isolation, passes all boundary/edit-equivalence tests on CPU and MI210, and records non-QSA row-list reservation byte audit.

### `KPF-FIRSTUSER-CKPT-REPLAY-1` (P3 -> `handoffs/active/kv-cache-program.md` / Track `kv-prefix-fork-and-paged-attention`)
- [ ] **KPF-FIRSTUSER-CKPT-REPLAY-1** [inference] Replay an np=8 shared-system-prompt two-wave workload on v13.1 server-context.cpp counting cache_n prefix misses (PR #34490 test shape); if misses reproduce, port first-user checkpoint exemption and pre-batch n_tokens_start near_prompt_end check around our KPF-15/kv_reorder junction and verify 5/5 prefix hits with zero regression.
      · done when: np=8 two-wave replay receipt reports baseline cache_n misses; if >0, patched v13.1 passes 5/5 wave-2 shared-prefix hits + KPF unit tests without regression.
      · gate: none        · inputs: `research/deep-dives/intake-20261213-dec13/d03-llamacpp-runtime-and-exllamav3.md`
- **Brief `--where`:** `llama.cpp:tools/server/server-context.cpp`
- **Brief `--approach`:** Reproduce PR #34490 8-slot 2-wave shared-prefix scenario on v13.1; if wave-2 misses prefix, adapt first-user exemption and n_tokens_start prompt-end offset around KPF-15/kv_reorder.
- **Brief `--acceptance`:** np=8 shared-system-prompt 2-wave replay measures cache_n misses on v13.1; if >0, ported first-user + pre-batch prompt-end checkpoint fix clears 5/5 hits and KPF regression tests.

### `CPU-IQ2-VNNI-CODEGEN-SCREEN-1` (P4 -> `handoffs/active/cpu-decode-roofline-program.md` / Track `cpu-prefill-compute-large-models`)
- [ ] **CPU-IQ2-VNNI-CODEGEN-SCREEN-1** [inference] Inspect Linux GCC/Clang disassembly of v13.1 ggml/src/ggml-cpu/arch/x86/quants.c AVX512-VNNI IQ2_XXS/IQ2_XS/IQ1_M microkernels against PR #34472 memory-source broadcasts and hoisted activation addressing, and run a paired Zen 5 pp512 ABBA screen (GO >=3% pp512 with bit-exact PPL, else DROP as MSVC-only).
      · done when: Disassembly audit + paired Zen 5 pp512 ABBA receipt for IQ2_XXS/IQ2_XS/IQ1_M files GO (>=3% gain, bit-exact) or DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261213-dec13/d02-llamacpp-kernel-prs.md`
- **Brief `--where`:** `llama.cpp:ggml/src/ggml-cpu/arch/x86/quants.c`
- **Brief `--approach`:** Map executed IQ2/IQ1 consumers on v13.1, inspect Linux compiler codegen for redundant broadcasts/address arithmetic vs PR #34472, and run paired Zen 5 pp512 ABBA if codegen differs.
- **Brief `--acceptance`:** Disassembly confirms whether Linux GCC/Clang already emits memory-source vpbroadcastd and paired Zen 5 pp512 ABBA files GO (>=3%, bit-exact) or DROP verdict.

### `CPU-TOPP-PREFILTER-BENCH-1` (P4 -> `handoffs/active/cpu-decode-roofline-program.md` / Track `cpu-decode-roofline-program`)
- [ ] **CPU-TOPP-PREFILTER-BENCH-1** [inference] Audit served orchestrator/server sampler chains for top_p/min_p without top_k at V=248K (Qwen4) and microbench PR #34538 max-30 logit tail pre-filter + dynamic histogram partial sort against v13.1 (including OPT-83 AVX-512 softmax) on Zen 5 (GO >=0.3 ms/tok saved on served chain, else DROP).
      · done when: Sampler-chain audit + Zen 5 microbench receipt at V=248K comparing stock v13.1, OPT-83, and PR #34538 files GO (>=0.3 ms/tok saved) or DROP.
      · gate: none        · inputs: `research/deep-dives/intake-20261213-dec13/d03-llamacpp-runtime-and-exllamav3.md`
- **Brief `--where`:** `llama.cpp:src/llama-sampler.cpp`
- **Brief `--approach`:** Verify production sampler chains, benchmark top_p/min_p CPU latency at V=248K on Zen 5 across stock v13.1, OPT-83 AVX-512 softmax, and PR #34538 max-30 pre-filter to decide AVX-512 port.
- **Brief `--acceptance`:** Audit confirms whether served chains run top_p/min_p without top_k at V=248K and Zen 5 microbench files GO (>=0.3 ms/tok saved vs v13.1/OPT-83) or DROP.

### `DF2-CONFIDENCE-TRUNC-SCREEN-1` (P5 -> `handoffs/active/speculative-decoding.md` / Track `dflash2-block-drafter-experimental-build`)
- [ ] **DF2-CONFIDENCE-TRUNC-SCREEN-1** [inference] Screen ExLlamaV3 v1.7.3 DraftConfidenceCalibrator-style early draft truncation using existing DFlash2 drafter logit confidence scores against fixed block size on Qwen4-35B-A3B (6-control held-out prompt split; GO >=2% paired tok/s at 0 greedy token divergence, else DROP).
      · done when: Offline calibration + paired ABBA live screen on Qwen4-35B-A3B files GO (>=2% tok/s, 0 greedy divergence) or DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261213-dec13/d03-llamacpp-runtime-and-exllamav3.md`
- **Brief `--where`:** `llama.cpp:src/models/dflash.cpp`
- **Brief `--approach`:** Extract per-position DFlash2 drafter logit confidence on held-out calibration prompts, pick truncation threshold, and run paired ABBA tok/s + greedy parity check vs fixed block size.
- **Brief `--acceptance`:** Held-out calibration + paired ABBA receipt compares dynamic confidence truncation vs fixed DFlash2 block size on Qwen4-35B-A3B with GO (>=2% tok/s, bit-exact greedy) or DROP.

### `VERIFY-QUERY-ROT-HOIST-AUDIT-1` (P5 -> `handoffs/active/autokernel-loop.md` / Track `autokernel-research-loop`)
- [ ] **VERIFY-QUERY-ROT-HOIST-AUDIT-1** [non-inference] Audit v13.1 split-KV flash-attention verify kernels (ggml/src/ggml-cuda/fattn-tile.cuh and kv_rot paths) to determine whether query rotation/Hadamard transforms execute redundantly per KV partition rather than once pre-op, filing a concrete hoist patch estimate if confirmed or closing DROP.
      · done when: Read-only kernel audit report pinning exact v13.1 file:line confirms whether query rotation is per-partition or already hoisted, with hoist estimate or DROP.
      · gate: none        · inputs: `research/deep-dives/intake-20261213-dec13/d04-rocm-rewind-ultraquant-moat.md`
- **Brief `--where`:** `llama.cpp:ggml/src/ggml-cuda/fattn-tile.cuh`
- **Brief `--approach`:** Inspect v13.1 split-KV verify kernels and rotated-KV attention paths to check if query rotation repeats across KV partitions (as in UltraQuant's 13% verify win) or is already pre-applied.
- **Brief `--acceptance`:** Pinned v13.1 code audit of fattn split-KV verify paths confirms redundant per-partition query rotation (with hoist spec) or closes DROP if already hoisted/not applicable.

### `AKX-MOAT-WAVE64-GUARD-1` (P6 -> `handoffs/active/autokernel-akx-program.md` / Track `autokernel-cross-workload-keep-gate`)
- [ ] **AKX-MOAT-WAVE64-GUARD-1** [non-inference] Add MOAT wave64 fault-pattern checks (uint32 ballot truncation, over-wide __shfl width clamp, warpSize-sized shared arrays, __HIP_PLATFORM_AMD__ ordering before hip_runtime.h, and -ffp-contract=fast vs bit-exact gates) into AutoKernel static preflight checks plus unit tests, and run a bounded static inspection of magnitudedev/magnitude@61035d0bb25b Seismic AVX-512 lowering against our Zen 5 cost model.
      · done when: All 5 MOAT wave64 static rules pass targeted unit tests with synthetic positive/negative fixtures, ruff clean, and Seismic AVX-512 analytic-model comparison note filed.
      · gate: none        · inputs: `research/deep-dives/intake-20261213-dec13/d04-rocm-rewind-ultraquant-moat.md` `research/deep-dives/intake-20261213-dec13/d05-magnitude-and-gcpu.md`
- **Brief `--where`:** `epyc-root:scripts/autokernel/reciprocal_source_preflight.py`, `epyc-root:scripts/autokernel/primitive_contracts.py`
- **Brief `--approach`:** Extend AutoKernel static preflight with MOAT's 5 wave64 bug patterns plus positive/negative unit tests, and write a bounded static comparison of Seismic's AVX-512 chip-spec lowering at 61035d0bb25b.
- **Brief `--acceptance`:** AutoKernel static preflight enforces all 5 MOAT wave64 fault checks with passing unit tests (positive/negative fixtures) + ruff clean, and static Seismic AVX-512 vs Zen 5 model note filed.

### `EVL-SKILL-TRIGGER-AND-REGRESSION-1` (P7 -> `handoffs/active/eval-tower-program.md` / Track `scoring-infra-standardization`)
- [ ] **EVL-SKILL-TRIGGER-AND-REGRESSION-1** [non-inference] Build a skill-trigger eval harness for .claude/skills (starting with research-intake: frozen CSV of explicit/implicit/contextual/negative prompts scored from captured session traces reporting FP/FN rates after verifying headless trace skill visibility) plus a deterministic failure-trace-to-regression-case promotion helper appending failed REPL/skill trace SHAs and checks to a frozen regression CSV.
      · done when: Headless trace visibility verified, skill-trigger CSV + scorer passes targeted pytest reporting FP/FN on synthetic/captured traces, and failure-trace regression promotion CLI + tests pass ruff clean.
      · gate: none        · inputs: `research/deep-dives/intake-20261213-dec13/d08-openai-eval-guides.md`
- **Brief `--where`:** `epyc-root:scripts/vidya/adapters/skillbank_ab.py`, `epyc-root:tests/skills/test_skill_interpreters.py`
- **Brief `--approach`:** Confirm Claude Code headless trace exposes skill invocation, add frozen explicit/implicit/negative prompt CSV + scorer for .claude/skills, and add deterministic failure-trace regression CSV promoter.
- **Brief `--acceptance`:** Skill-trigger CSV + trace scorer (reporting FP/FN for research-intake) and failure-trace-to-regression promotion CLI pass targeted pytest and ruff clean without Codex-specific coupling.

### `HARNESS-COW-SANDBOX-FORK-1` (P7 -> `handoffs/active/harness-program.md` / Track `harness-improvement-loop`)
- [ ] **HARNESS-COW-SANDBOX-FORK-1** [non-inference] Prototype disposable Linux userns + overlayfs candidate forks (with memfd transient payloads) for best-of-N patch testing in epyc-orchestrator, benchmarking fork/teardown latency, cleanup reliability, and escape-containment fixtures against git worktree / bwrap on Zen 5 EPYC.
      · done when: Prototype + containment/cleanup pytest suite + paired fork/teardown latency receipt vs git worktree / bwrap pass with ruff clean and GO/DROP recommendation.
      · gate: none        · inputs: `research/deep-dives/intake-20261213-dec13/d05-magnitude-and-gcpu.md`
- **Brief `--where`:** `epyc-orchestrator:src/repl_environment/exec_sandbox.py`
- **Brief `--approach`:** Implement disposable Linux userns+overlayfs candidate workspace fork with memfd transient payloads in exec_sandbox, verify cleanup/escape tests, and benchmark best-of-N fork overhead vs git worktree.
- **Brief `--acceptance`:** Disposable userns+overlayfs+memfd candidate fork prototype passes containment/cleanup pytest suite and files latency/reliability comparison vs git worktree / bwrap on Zen 5.

### `MEM-BM25F-FIELD-WEIGHT-SCREEN-1` (P7 -> `handoffs/active/memory-program.md` / Track `repl-session-memory-maturity`)
- [ ] **MEM-BM25F-FIELD-WEIGHT-SCREEN-1** [non-inference] Add an offline BM25F field-weighting arm (weighting aliases/title/answers above body) to the existing REPL raw-log FTS5+dense+RRF retrieval eval on frozen held-out queries (GO >=+2% MRR/Recall@5 with zero latency regression, else DROP; no MCP/dream component adoption).
      · done when: Offline held-out REPL retrieval eval receipt compares incumbent FTS5+dense+RRF vs BM25F field-weighted arm with pytest + ruff clean and GO/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261213-dec13/d07-drex-max-and-memory-bridge.md`
- **Brief `--where`:** `epyc-root:scripts/vidya/adapters/repl_retrieval_eval.py`, `epyc-orchestrator:src/repl_environment/query_memory.py`
- **Brief `--approach`:** Add field-weighted BM25F scoring arm (aliases/title/answers > body) to existing repl_retrieval_eval harness and evaluate against incumbent FTS5+dense+RRF on frozen held-out queries.
- **Brief `--acceptance`:** Offline BM25F field-weighted arm runs on frozen held-out REPL raw-log retrieval suite with pytest passing and files GO (>=+2% MRR/Recall@5) or DROP verdict.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| D01-A1 | intake-3977 (D01-A1) | Env-gated (LLAMA_MOE_TOKEN_ALPHA_KTRAIN) ~15-line build_moe_ffn token-alpha patch; KLD vs k_train baseline + A/A floor at r in {4,6} on Qwen4-35B-A3B/Q38FN CPU, plain reduction vs token alpha, plus tg A/B; patch or disable qwen4exp-fused.cpp path. | P1 / MOE-TOKEN-ALPHA-CPU-SCREEN-1 |
| D01-A2 | intake-3977 (D01-A2) | On gfx90a verify HIP topk-moe fusion still fires at r==k_train and with alpha on; B=1 tg128 cost at k=8/12/16. | P1 / MOE-TOKEN-ALPHA-MI210-FUSION-SCREEN-1 |
| D01-A3 | intake-3978 (D01-A3) | k>k_train (12/16) + token alpha quality arm. | M4 |
| D01-A4 | intake-3977 (D01-A4) | DS41F sigmoid+bias token-alpha analogue (unbiased mass over biased selection) for CPU k-reduction. | K1 |
| D01-A5 | intake-3977 (D01-A5) | Global alpha grid search. | decline: global alpha grid search overturned (149 vs 150 inside 5-item baseline noise; token-level alpha dominates) |
| D01-A6 | intake-3977 (D01-A6) | Add renormalization-overshoot caveat + token-alpha pointer to expert-reduction section. | K1 |
| D01-A7 | intake-3977 (D01-A7) | Guard token alpha off for l1+RMSNorm (Gemma4) and norm_w=false models inside the A1 patch. | P1 / MOE-TOKEN-ALPHA-CPU-SCREEN-1 |
| D01-A8 | intake-3980 (D01-A8) | Port community hook verbatim. | decline: verbatim SGLang hook port invalid for llama.cpp graph and DeepSeek sigmoid+bias routers |
| D02-A1 | intake-3981 (D02-A1) | Adapt packed table16 to champion convert.cu and IQ4_NL GET_ROWS; retain unaligned-safe loads and BF16 fallback; separately estimate IQ4_XS/MXFP4 GET_ROWS enablement. | P2 / HIP-TABLE16-IQ4XS-CONVERT-1 |
| D02-A2 | intake-3982 (D02-A2) | Map executed IQ2_XXS/IQ2_XS/IQ1_M matrix consumers and compare full-loop compiler output for excess GPR broadcasts/address arithmetic; estimate tiled-backend integration separately. | P4 / CPU-IQ2-VNNI-CODEGEN-SCREEN-1 |
| D02-A3 | intake-3983 (D02-A3) | Add independent double phase/rotation oracle at 1M and 2M; adapt CPU double generation through scalar, MRoPE, AVX512 fast cache and fused callers without narrowing phase to float. | P2 / ROPE-1M-PHASE-PRECISION-1 |
| D02-A4 | intake-3983 (D02-A4) | Prepare native-FP64 and double-float gfx90a RoPE variants including champion fused implementations; compare precision/resources before timing. | P2 / ROPE-1M-PHASE-PRECISION-1 |
| D02-A5 | intake-3984 (D02-A5) | Bound champion rebuilt-block gather/pool/norm/RoPE after sequence remove/copy/restore, preserving idxk cache, stream isolation and ordering. | P3 / QSA-BOUNDED-REPOOL-1 |
| D02-A6 | intake-3984 (D02-A6) | Trace reservation/dispatch bytes for generic non-QSA row lists with quantized/asymmetric KV and prefill/verify query counts; prepare per-context fallback only for demonstrated uncovered full-cache conversion routes. | P3 / QSA-BOUNDED-REPOOL-1 |
| D02-A7 | intake-3984 (D02-A7) | Translate one/all/empty selected-row and top-k boundary cases to champion interfaces; add chunk tail and forced edit/re-pool equivalence cases. | P3 / QSA-BOUNDED-REPOOL-1 |
| D03-A1 | intake-3985 (D03-A1) | Microbench PR #34538 top_p/min_p at V=248-262K on Zen 5 vs v13.1 incl. OPT-83 AVX-512 softmax; first confirm served chain uses top_p without top_k | P4 / CPU-TOPP-PREFILTER-BENCH-1 |
| D03-A2 | intake-3985 (D03-A2) | Port max-30 tail pre-filter as AVX-512 min/max scan on top of OPT-83 (not the PR's SSE2 path) | M4 |
| D03-A3 | intake-3986 (D03-A3) | Replay np=8 shared-system-prompt waves on v13.1 and count cache_n misses like PR test (147 vs 104/108); port first_user exemption + n_tokens_start prompt-end match if reproduced | P3 / KPF-FIRSTUSER-CKPT-REPLAY-1 |
| D03-A4 | intake-3986 (D03-A4) | Track reviewer's follow-up on make-room eviction keeping oldest checkpoint under small --ctx-checkpoints | M4 |
| D03-A5 | intake-3987 (D03-A5) | Screen ExLlamaV3 DraftConfidenceCalibrator-style confidence truncation against INF-50 DFlash2 fixed block size using drafter logit score | P5 / DF2-CONFIDENCE-TRUNC-SCREEN-1 |
| D03-A6 | intake-3987 (D03-A6) | Sysmem (hipHostRegister mapped) QSA/DSA KV offload for >HBM contexts | decline: sysmem QSA/DSA PCIe offload ~60x slower than HBM2e; MI210 already certifies 1.95M resident QSA |
| D03-A7 | intake-3987 (D03-A7) | Mine ngram_codec/embedding.py for INF-80 EXL3 port embedding-table handling | K1 |
| D04-A1 | intake-3988 (D04-A1) | Screen DFlash2 acceptance flatness on v13.1 27B at 8k/64k/128K (np=1 and np=4), reading existing tok/s+accept logs before any new row; confirm SWA-ring drafter holds acceptance | M1 |
| D04-A2 | intake-3988 (D04-A2) | Port ReWiND rotary re-basing into llama.cpp drafters | decline: ReWiND rotary re-basing fixes vLLM fixed-size lookup table only; llama.cpp computes RoPE directly |
| D04-A3 | intake-3989 (D04-A3) | Ingest Windowed-MTP arXiv:2607.21535 to check whether our MTP (Qwen3.6/3.8 MTP) draft path pays a full-context draft-KV tax at long ctx | M1 |
| D04-A4 | intake-3990 (D04-A4) | Audit whether the gv_fattn verify path applies k_rot/Hadamard query rotation per KV partition (split-KV) rather than once; if so, hoist to a single pre-op | P5 / VERIFY-QUERY-ROT-HOIST-AUDIT-1 |
| D04-A5 | intake-3990 (D04-A5) | FP4 E2M1/UE8M0 4-bit KV on MI210 | decline: FP4 E2M1 KV unsupported on gfx90a CDNA2 and only pays off at concurrency >=32 |
| D04-A6 | intake-3990 (D04-A6) | Adopt acceptance-pinning methodology note: when replaying synthetic-payload traces, pin acceptance from a real-text measurement and report it as pin, not result | K1 |
| D04-A7 | intake-3991 (D04-A7) | Add MOAT wave64 fault patterns (uint32 ballot cast, over-wide __shfl width clamp, warpSize-sized arrays, __HIP_PLATFORM_AMD__ before hip_runtime.h, -ffp-contract=fast cross-expression FMA vs bit-exact tests) to the advisory wave64 static check | P6 / AKX-MOAT-WAVE64-GUARD-1 |
| D04-A8 | intake-3991 (D04-A8) | Install moat-cuda-to-rocm skill via npx / adopt MOAT pipeline | decline: unpinned third-party npx MOAT skill violates supply-chain pinning; rules extracted directly |
| D05-A1 | intake-1979 (D05-A1) | Screen pinned Seismic compiler legality, emitted Vulkan and CPU code for a representative current quant and compare against v13.1 on matched correctness and workload; inspect device capabilities first. | P6 / AKX-MOAT-WAVE64-GUARD-1 |
| D05-A2 | intake-3993 (D05-A2) | Instrument resident KV versus existing slot save/restore across warm multi-turn requests, then scope a HIP graph/scheduler prototype only if host scheduling is material. | M4 |
| D05-A3 | intake-3993 (D05-A3) | Prototype disposable Linux userns plus overlayfs candidate forks with memfd for transient payloads; compare worktree and existing isolation on realistic best-of-N tests, cleanup and escape controls. | P7 / HARNESS-COW-SANDBOX-FORK-1 |
| D05-A4 | intake-3992 (D05-A4) | Recheck the original thread and release claims against an immutable source and measured matched benchmarks. | M4 |
| D05-A5 | intake-3994 (D05-A5) | Retain the mathematical manuscripts as background; no inference change follows from inspected source. | K1 |
| D06-A1 | intake-3995 (D06-A1) | Add Unbound's 21%-empty-at-low-effort figure as a corroborating citation in the HARNESS-LOWBIT-TRACE-CENSUS-1 inputs; no new run. | K1 |
| D06-A2 | intake-3995 (D06-A2) | Serve or evaluate Unbound weights. | decline: abliterated community Unbound weights fail supply-chain GGUF / Lexotomy tool-safety posture |
| D06-A3 | intake-3996 (D06-A3) | Download or evaluate Unbound GGUF. | decline: Unbound GGUF declined under supply-chain GGUF / Lexotomy supply-chain posture |
| D06-A4 | intake-3997 (D06-A4) | Optional Colab research base for character/post-training experiments. | M3 |
| D06-A5 | intake-3998 (D06-A5) | Port NVFP4/MXFP8 checkpoint to GGUF for MI210/EPYC. | decline: NVFP4/MXFP8 Inkling-2-Mini-Base weights lack native gfx90a path and Inkling-2-Mini retired Dec 10 |
| D07-A1 | intake-4000 (D07-A1) | Fold Drex Max v2 into the existing M2 monitor with Bison-1 (intake-3174); reopen on same trigger (non-causal full-attn gate / native /v1/systemone). | M2 |
| D07-A2 | intake-4000 (D07-A2) | Use calibration (Brier/ECE) as the comparator metric for the MemRL escalation gate; do not adopt Drex as a router. | K1 |
| D07-A3 | intake-4001 (D07-A3) | Per-file repo triage with decision model. | decline: promoter Heatmap scan claims remain quarantined/unverified without precision/recall or public tool |
| D07-A4 | intake-4002 (D07-A4) | Optional cheap offline screen: add BM25F field weights (aliases/title/answers over body) arm to the REPL raw-log hybrid eval. | P7 / MEM-BM25F-FIELD-WEIGHT-SCREEN-1 |
| D07-A5 | intake-4002 (D07-A5) | Whole component adoption (MCP server, LLM dream). | decline: whole claude-memory-bridge MCP/LLM-dream stack duplicates existing memory program without eval |
| D08-A1 | intake-4005 (D08-A1) | Build a skill-trigger eval for .claude/skills (start with research-intake): CSV of id,should_trigger,prompt with explicit/implicit/contextual/negative rows, scored from captured session event traces; report false-positive and false-negative trigger rate per skill. | P7 / EVL-SKILL-TRIGGER-AND-REGRESSION-1 |
| D08-A2 | intake-4005 (D08-A2) | Add process/efficiency deterministic checks for skill runs: expected command order, command-count thrash ceiling, token budget from trace, and git-status cleanliness allowlist after the run. | M4 |
| D08-A3 | intake-4004 (D08-A3) | Define a failure-trace to regression-case promotion step: any REPL/skill trace flagged failed gets a manual-fix record appended to a fixed regression CSV (id, source trace sha, check). | P7 / EVL-SKILL-TRIGGER-AND-REGRESSION-1 |
| D08-A4 | intake-4003 (D08-A4) | Add judge length/verbosity-bias control (length-matched pair audit) next to EVL14-JUDGE-ORDER-SWAP-AUDIT-1. | M4 |
| D08-A5 | intake-4003 (D08-A5) | Re-implement generic eval-driven-development, human-agreement calibration, tool-selection/data-precision evals. | decline: generic EDD, judge human-agreement calibration, and tool-eval patterns already covered in eval-tower-program |
| D08-A6 | intake-4005 (D08-A6) | Port the Codex-specific harness (codex exec --json, --output-schema). | decline: Codex-specific JSON/schema harness non-transferable to Claude Code skill runner |
| W1A-A1 | intake-4006 (W1A-A1) | Do not use this page as a baseline; any Magnitude-vs-v13.1 comparison must be self-measured on MI210/EPYC. | K1 |
| W1A-A2 | intake-4006 (W1A-A2) | Decline treating NVFP4 rows as relevant; MI210 has no native FP4/FP8. | decline: NVFP4 consumer-NVIDIA benchmark rows inapplicable to MI210 CDNA2 (no FP4/FP8) |
| W1B-A1 | intake-4007 (W1B-A1) | Cheap screen: wire n_expert_used_il into qwen3moe/qwen35moe builders in an experimental branch and run a hand-set non-uniform top-k GGUF array vs uniform r at equal sum, with and without token alpha, KLD vs baseline. | P1 / MOE-TOKEN-ALPHA-CPU-SCREEN-1 |
| W1B-A2 | intake-4007 (W1B-A2) | Replace LExI's synthetic-Gaussian Frobenius proxy with a KLD/real-activation per-layer sensitivity sweep before the evolutionary/greedy allocator. | M4 |
| W1B-A3 | intake-4007 (W1B-A3) | Treat LExI as the allocation layer and token alpha as the correction layer in one combined arm; test only on Qwen-family renormalizing models, not Gemma4. | K1 |
| W1B-A4 | intake-4007 (W1B-A4) | Adopt LExI throughput numbers as expectations for our hardware. | decline: H100 batch-16 vLLM throughput numbers do not transfer to bandwidth-bound MI210/EPYC decode |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-1979",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / AKX-MOAT-WAVE64-GUARD-1 inspects Seismic AVX-512 lowering already present at 61035d0bb25b; M4 monitors Dec 15 claims."
      ]
    },
    {
      "id": "intake-3977",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md",
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / MOE-TOKEN-ALPHA-CPU-SCREEN-1 and MOE-TOKEN-ALPHA-MI210-FUSION-SCREEN-1 implement and screen Eq. 4 token-alpha on v13.1."
      ]
    },
    {
      "id": "intake-3978",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 holds k>k_train quality arm pending MI210 bandwidth screen in P1; single-author SGLang issue."
      ]
    },
    {
      "id": "intake-3979",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 retains single-author benchmark caveat (149 vs 150 global-alpha diff inside 5-item baseline noise); global-alpha grid declined."
      ]
    },
    {
      "id": "intake-3980",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Verbatim SGLang Python hook declined for llama.cpp graph and DeepSeek sigmoid+bias routers; core Eq. 4 routed via intake-3977."
      ]
    },
    {
      "id": "intake-3981",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / HIP-TABLE16-IQ4XS-CONVERT-1 ports PR #34534 packed table16 lookups to v13.1 convert.cu/getrows.cu."
      ]
    },
    {
      "id": "intake-3982",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / CPU-IQ2-VNNI-CODEGEN-SCREEN-1 audits Linux GCC/Clang codegen and Zen 5 pp512 vs MSVC-only PR #34472."
      ]
    },
    {
      "id": "intake-3983",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / ROPE-1M-PHASE-PRECISION-1 adds d1M/d2M FP64 oracle, CPU double RoPE, and MI210 native-FP64 vs Cody-Waite comparison."
      ]
    },
    {
      "id": "intake-3984",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / QSA-BOUNDED-REPOOL-1 ports bounded post-edit re-pool, boundary tests, and non-QSA reservation audit."
      ]
    },
    {
      "id": "intake-3985",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / CPU-TOPP-PREFILTER-BENCH-1 audits served sampler chain and benchmarks PR #34538 vs OPT-83 at V=248K on Zen 5."
      ]
    },
    {
      "id": "intake-3986",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / KPF-FIRSTUSER-CKPT-REPLAY-1 replays np=8 2-wave shared prefix on v13.1 and ports PR #34490 around KPF-15 if reproduced."
      ]
    },
    {
      "id": "intake-3987",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / DF2-CONFIDENCE-TRUNC-SCREEN-1 screens ExLlamaV3 confidence-calibrated draft truncation; PCIe QSA offload declined; K1 retains trellis embedding note."
      ]
    },
    {
      "id": "intake-3988",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 monitors DFlash2 SWA-ring acceptance flatness at >=128K/1M; v13.1 already implements sliding window and direct RoPE (re-basing declined)."
      ]
    },
    {
      "id": "intake-3989",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 tracks intake-2739 Windowed-MTP for native MTP long-context draft KV cost alongside ReWiND companion blog."
      ]
    },
    {
      "id": "intake-3990",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-loop.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / VERIFY-QUERY-ROT-HOIST-AUDIT-1 audits split-KV verify query-rotation hoisting; FP4 KV declined on MI210 CDNA2; K1 retains acceptance-pinning note."
      ]
    },
    {
      "id": "intake-3991",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / AKX-MOAT-WAVE64-GUARD-1 integrates MOAT's 5 wave64 static fault checks; unpinned npx skill install declined."
      ]
    },
    {
      "id": "intake-3992",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitors quarantined inline Dec 11 compiler speedup claims pending public Dec 15 release and measured baselines; stage1-unverified."
      ]
    },
    {
      "id": "intake-3993",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / HARNESS-COW-SANDBOX-FORK-1 transfers GCPU CoW fork primitive to Zen 5 Linux userns+overlayfs+memfd; M4 monitors warm KV scheduling."
      ]
    },
    {
      "id": "intake-3994",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 retains Generated-Computers/Theory P-vs-NC mathematical manuscripts as background with zero inference impact."
      ]
    },
    {
      "id": "intake-3995",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 adds corroborated 21% low-effort empty-answer citation to HARNESS-LOWBIT-TRACE-CENSUS-1; serving abliterated weights declined under SEC-GGUF."
      ]
    },
    {
      "id": "intake-3996",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Abliterated community Qwen4-35B-A3B-Unbound GGUF declined under SEC-GGUF/Control-Boundary Lexotomy policy."
      ]
    },
    {
      "id": "intake-3997",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 records Inkling-2-Mini-Base as optional unqueued Colab research base (Inkling-2-Mini retired from serving Dec 10)."
      ]
    },
    {
      "id": "intake-3998",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "NVFP4/MXFP8 Inkling-2-Mini-Base weights have no native gfx90a path and Inkling-2-Mini retired Dec 10; base architecture tracked via M3."
      ]
    },
    {
      "id": "intake-3999",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "nace.ai blog gated by HTTP 429 Vercel Security Checkpoint (stage1-unverified, zero numbers cited); tracked via M2 alongside verified DeepInfra card intake-4000."
      ]
    },
    {
      "id": "intake-4000",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 folds verified DeepInfra Drex Max v2 (Qwen3.8-27B hybrid + 255-way head, API-only FP4) into Bison-1 monitor; K1 adopts Brier/ECE comparator note."
      ]
    },
    {
      "id": "intake-4001",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Quarantined promoter Drex Heatmap repo-scan claims (stage1-unverified, no precision/recall or public tool) declined."
      ]
    },
    {
      "id": "intake-4002",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / MEM-BM25F-FIELD-WEIGHT-SCREEN-1 screens BM25F field weighting on existing REPL retrieval eval; whole MCP/LLM-dream stack declined."
      ]
    },
    {
      "id": "intake-4003",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitors judge length/verbosity-bias audit; generic EDD/judge calibration already covered in eval-tower-program."
      ]
    },
    {
      "id": "intake-4004",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / EVL-SKILL-TRIGGER-AND-REGRESSION-1 implements failure-trace-to-regression-case promotion step from OpenAI Agent Evals."
      ]
    },
    {
      "id": "intake-4005",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / EVL-SKILL-TRIGGER-AND-REGRESSION-1 builds .claude/skills trigger CSV+trace scorer; M4 monitors skill efficiency checks; Codex harness declined."
      ]
    },
    {
      "id": "intake-4006",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 records magnitude.dev/benchmarks non-baseline caveat (Apple/NVIDIA only, zero AMD/EPYC or speedup ratios); NVFP4 rows declined."
      ]
    },
    {
      "id": "intake-4007",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / MOE-TOKEN-ALPHA-CPU-SCREEN-1 wires existing n_expert_used_il(il) on Qwen builders and screens non-uniform vs uniform k; M4 monitors KLD sensitivity allocator."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Recover quality under MoE expert reduction on EPYC Zen 5 CPU decode (Qwen4-35B-A3B, Q38FN) and measure MI210 HBM2e bandwidth/fusion impact of token-alpha + per-layer n_expert_used_il.",
      "implementation_ref": "llama.cpp@b50185a54 src/llama-graph.cpp:2704-2750, ggml/src/ggml-cpu/ops.cpp:2644, src/models/qwen4exp-fused.cpp, src/models/qwen35moe.cpp, src/models/qwen3next.cpp",
      "gap": "Both fused ggml_moe_topk_norm and unfused build_moe_ffn renormalize top-r weights to 1 (norm overshoot); qwen4exp-fused.cpp duplicates build_moe_ffn; hparams.n_expert_used_il(il) exists but is unwired on Qwen3/Qwen4 MoE builders.",
      "operational_change": "Implement env-gated LLAMA_MOE_TOKEN_ALPHA_KTRAIN with router-family guards, wire n_expert_used_il(il) on Qwen builders, screen r in {4,6} on Zen 5 CPU and verify HIP topk-moe fusion + k in {4,6,8,12,16} on MI210.",
      "benefit_direction": "Higher CPU MoE decode tok/s at r<k_train without norm-overshoot KLD/Tool-JSON collapse, and measured MI210 fusion/bandwidth profile; bit-exact alpha=1 when OFF.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "Isolated experimental branch off v13.1@b50185a54; CPU screen on S2 Nodes 2+3, MI210 screen on S1 GPU 0/1; production activation remains gated by KLD<=0.005 and Tool-JSON parity.",
      "closure_basis": "Immediate env-gated implementation and 6-control screens retained; k>k_train quality arm and LExI evolutionary allocator remain dormant monitors until screens clear."
    },
    "P2": {
      "project_objective": "Cut IQ4_XS/MXFP4 dequant global loads/VGPRs on MI210 gfx90a and eliminate FP32 RoPE phase drift at 1M-2M certified QSA context depths on EPYC CPU and MI210.",
      "implementation_ref": "llama.cpp@b50185a54 ggml/src/ggml-cuda/convert.cu, getrows.cu, rope.cu, ggml/src/ggml-cpu/ops.cpp",
      "gap": "v13.1 convert.cu/getrows.cu do not use PR #34534 packed table16 lookups; v13.1 RoPE still narrows phase calculation to FP32 at 1M-2M contexts despite MI210 having full-rate FP64.",
      "operational_change": "Port packed table16 lookups to convert.cu/getrows.cu with TBO+ABBA screen, and add independent d1M/d2M FP64 RoPE oracle + CPU double RoPE + MI210 native-FP64 vs Cody-Waite comparison.",
      "benefit_direction": "Lower VGPR/global-load cost on IQ4_XS prefill/get_rows and exact 1M-2M RoPE phase precision with <=1% latency delta and 0 spills.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Isolated branch off v13.1@b50185a54; TBO bit-exactness and 0 spills required before promotion consideration.",
      "closure_basis": "Two disjoint low-level kernel uplifts retained for S1/S2; IQ4_XS/MXFP4 GET_ROWS full enablement scoped as follow-on estimate inside the receipt."
    },
    "P3": {
      "project_objective": "Harden v13.1 QSA 1M-2M slot lifecycle (edit/remove/copy re-pool bounds + non-QSA scratch audit) and verify multi-slot np=8 shared-system-prompt checkpoint reuse.",
      "implementation_ref": "llama.cpp@b50185a54 ggml/src/ggml-cuda/fattn-tile.cuh, src/llama-graph.cpp, tools/server/server-context.cpp",
      "gap": "After Wrap-Up #314 1M/2M VRAM fix, v13.1 still lacks PR #34480 bounded re-pool after sequence edits and boundary tests, and server-context.cpp lacks PR #34490 first-user checkpoint exemption and pre-batch near_prompt_end check.",
      "operational_change": "Port bounded QSA re-pool + boundary equivalence tests + non-QSA reservation audit, and run np=8 shared-prefix 2-wave replay porting PR #34490 fixes around KPF-15 if misses reproduce.",
      "benefit_direction": "Eliminate post-edit QSA re-pool OOM/drift risk and prevent wave-2 shared-prefix cache misses at np>=4 with zero idxk/KPF regressions.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Isolated branch off v13.1@b50185a54; CPU+MI210 boundary parity and np=8 5/5 prefix-hit verification required prior to merge.",
      "closure_basis": "Immediate bounded re-pool + np=8 replay retained; reviewer make-room eviction edge case remains dormant monitor."
    },
    "P4": {
      "project_objective": "Test two upstream Zen 5 CPU efficiency PRs (#34472 IQ2 AVX512-VNNI broadcasts and #34538 V=248K top-p tail pre-filter) against our real Linux GCC/Clang + OPT-83 v13.1 baseline.",
      "implementation_ref": "llama.cpp@b50185a54 ggml/src/ggml-cpu/arch/x86/quants.c, src/llama-sampler.cpp",
      "gap": "PR #34472 only measured MSVC on Windows (Linux GCC/Clang codegen unverified); v13.1 top_p_apply has no max-30 tail pre-filter and OPT-83 AVX-512 softmax is off by default.",
      "operational_change": "Run Linux disassembly + paired Zen 5 pp512 ABBA for #34472 and served-chain audit + V=248K Zen 5 microbench for #34538 vs OPT-83.",
      "benefit_direction": "Fast GO/DROP decision on real Zen 5 Linux prefill and high-vocab sampling overhead without porting MSVC-only or unused SSE2 paths.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "S2 CPU-only isolated screens on Nodes 2+3; strict GO thresholds (>=3% pp512 / >=0.3 ms/tok) before any AVX-512 port.",
      "closure_basis": "Deciding microbench/disassembly screens retained; AVX-512 max-30 port stays dormant monitor pending screen GO."
    },
    "P5": {
      "project_objective": "Improve DFlash2 speculative verification efficiency via dynamic confidence truncation and confirm whether v13.1 split-KV verify repeats query rotation per partition.",
      "implementation_ref": "llama.cpp@b50185a54 src/models/dflash.cpp, ggml/src/ggml-cuda/fattn-tile.cuh",
      "gap": "INF-50 DFlash2 uses a fixed draft block size (no confidence-calibrated early truncation as in ExLlamaV3 v1.7.3); unclear whether v13.1 split-KV verify hoists query rotation once pre-op as in UltraQuant.",
      "operational_change": "Run held-out calibration + paired ABBA dynamic truncation screen on Qwen4-35B-A3B and a read-only v13.1 verify-kernel rotation-hoist audit.",
      "benefit_direction": "Higher effective spec-decode tok/s at zero greedy divergence and fast confirmation of any redundant verify-path rotation work.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Non-inference code audit runs immediately on S3/S1; DFlash2 screen runs on isolated S1/S2 slot with bit-exact greedy gate.",
      "closure_basis": "Cheap deciding probe + read-only audit retained; FP4 KV and sysmem QSA offload explicitly declined."
    },
    "P6": {
      "project_objective": "Harden AutoKernel wave64 static preflight with MOAT fault patterns (including -ffp-contract=fast) and statically benchmark Magnitude Seismic AVX-512 chip-spec lowering against our Zen 5 cost model.",
      "implementation_ref": "epyc-root@b804b1e97 scripts/autokernel/reciprocal_source_preflight.py, primitive_contracts.py; magnitudedev/magnitude@61035d0bb25b",
      "gap": "Current wave64 static check does not guard against all 5 MOAT CDNA wave64 fault classes (notably -ffp-contract=fast breaking bit-exact tests); Magnitude's already-landed Seismic AVX-512 lowering has not been inspected against our Zen 5 model.",
      "operational_change": "Add 5 MOAT wave64 checks + unit fixtures to AutoKernel static preflight and write a bounded static inspection of Seismic AVX-512 lowering.",
      "benefit_direction": "Fewer silent wave64 miscompiles/bit-drift regressions in AutoKernel and grounded analytic-vs-search insight without adopting unverified vendor speedups.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Pure non-inference S3 work on spare cores 20-23; respects autonomous-loop hold; zero GPU execution.",
      "closure_basis": "Immediate deterministic static guard + bounded static inspection retained; unverified Dec 11 speedup claims remain monitor-only."
    },
    "P7": {
      "project_objective": "Close three non-inference harness/eval/memory gaps: explicit .claude/skills trigger eval + failure-trace regression pipeline, Linux CoW sandbox forks for best-of-N patches, and BM25F field weights in REPL memory eval.",
      "implementation_ref": "epyc-root@b804b1e97 tests/skills/, scripts/vidya/adapters/{skillbank_ab.py,repl_retrieval_eval.py}; epyc-orchestrator src/repl_environment/{exec_sandbox.py,query_memory.py}",
      "gap": "tests/skills lacks behavioral trigger FP/FN eval and automated failure-trace->regression CSV promotion; exec_sandbox lacks disposable userns+overlayfs+memfd CoW candidate forks; REPL FTS5+dense+RRF eval has no BM25F field-weight comparator.",
      "operational_change": "Ship skill-trigger CSV+scorer + trace-to-regression CLI, prototype disposable userns+overlayfs+memfd candidate forks, and run offline BM25F arm on frozen REPL retrieval queries.",
      "benefit_direction": "Measurable skill-trigger reliability, faster isolated best-of-N patch testing on Zen 5, and tested retrieval field-weighting with zero external service sprawl.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Pure non-inference S3 work (nice -n 19 taskset -c 20-23, HIP_VISIBLE_DEVICES=-1); isolated unit tests and offline evals only.",
      "closure_basis": "Three tight non-inference deliverables retained; Codex-specific tooling, whole claude-memory-bridge MCP/dream stack, and already-covered EDD patterns declined."
    },
    "M1": {
      "project_objective": "Monitor DFlash2 SWA-ring acceptance flatness at >=128K-1M QSA depths and native MTP draft-KV cost (intake-2739 Windowed-MTP).",
      "implementation_ref": "llama.cpp@b50185a54 src/models/dflash.cpp:128-135, common/speculative.cpp:1725-1731; handoffs/active/speculative-decoding.md",
      "gap": "v13.1 already implements DFlash2 SWA-ring windowing and direct RoPE computation; acceptance flatness at >=128K/1M and native MTP full-KV draft cost remain unmeasured from long-depth logs.",
      "operational_change": "Durable monitor prose only \u2014 check existing >=128K/1M acceptance logs and intake-2739 before opening any new drafting task.",
      "benefit_direction": "Avoid redundant ReWiND work while catching any real acceptance collapse at extreme QSA depths.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Monitor only; reopen only if >=128K acceptance drops >15% vs 8K baseline or native MTP draft-KV exceeds 10% of step time.",
      "closure_basis": "v13.1 already covers ReWiND windowing + direct RoPE; no immediate implementation step justified until long-depth logs show acceptance drop."
    },
    "M2": {
      "project_objective": "Track single-forward-pass calibrated decision models (Drex Max v2 intake-4000 alongside Bison-1 intake-3174) for local routing/escalation.",
      "implementation_ref": "handoffs/active/routing-program.md (M2 Bison-1 monitor)",
      "gap": "Drex Max v2 is API-only FP4 (unrunnable on MI210); nace.ai blog is anti-bot-gated (HTTP 429) and DeepInfra card shows $0.06/1M without latency proof.",
      "operational_change": "Fold intake-4000 into existing M2 Bison-1 monitor prose; no active router integration task.",
      "benefit_direction": "Zero API lock-in while preserving architectural reference (Qwen3.8-27B hybrid + 255-way readout head) if open weights or local readout-head training gate fires.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Dormant monitor; reopen only if open non-FP4 weights land or native /v1/systemone readout-head gate fires.",
      "closure_basis": "API-only FP4 model cannot run locally on MI210; M2 Bison-1 monitor already tracks this exact architecture class."
    },
    "M3": {
      "project_objective": "Preserve Colab Ultra 20x INF-89 budget discipline and track Inkling-2-Mini-Base as optional unqueued research base.",
      "implementation_ref": "handoffs/active/colab-training-program.md (7-16 G4-h committed of ~200 G4-h); progress/2026-12/2026-12-10-s0-strategic.md:15",
      "gap": "Inkling-2-Mini was retired from production serving on Dec 10; Base checkpoint ships NVFP4/MXFP8 (no native gfx90a path) and is not tied to any active serving lane.",
      "operational_change": "Record Inkling-2-Mini-Base as unqueued optional Colab research reference only; 0 new Colab GPU-hours added.",
      "benefit_direction": "Protects Month-1 Colab budget for active Qwen4-35B-A3B DFlash2/Selector/Tsuki lanes.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Monitor only; reopen only if operator explicitly opens a looped-MoE post-training research lane.",
      "closure_basis": "Retired serving model; no operational gap on active production lineup."
    },
    "M4": {
      "project_objective": "Hold downstream conditional optimizations (k>k_train quality arm, OPT-83 AVX-512 max-30 port, LExI KLD allocator, warm resident KV scheduler, #34490 eviction follow-up, Dec 15 Magnitude release, skill efficiency & judge verbosity controls) behind observable triggers.",
      "implementation_ref": "handoffs/active/{cpu-decode-roofline-program.md,kv-cache-program.md,stack-lifecycle-program.md,autokernel-akx-program.md,eval-tower-program.md}",
      "gap": "Each item depends either on an upstream P1/P4/P7 screen clearing GO, an external Dec 15 release landing, or a measured scheduling/eviction bottleneck not yet demonstrated on v13.1.",
      "operational_change": "Record durable trigger prose under each owning handoff with zero premature checkboxes.",
      "benefit_direction": "Prevents speculative backlog churn while guaranteeing fast follow-through when a concrete trigger fires.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "Dormant triggers only; materialize checkboxes only when the stated screen/bottleneck trigger fires.",
      "closure_basis": "Every gated follow-on has an immediate deciding predecessor in P1-P7 or awaits an external artifact."
    },
    "K1": {
      "project_objective": "Retain verified architectural, methodological, and supply-chain findings (DS41F sigmoid-router math, MoE norm-overshoot chapter note, EXL3 trellis embedding layout, acceptance-pinning rule, Qwen4 low-effort empty-answer corroboration, Brier/ECE calibration metric, Theory math context, Magnitude non-baseline caveat) without filing spurious tasks.",
      "implementation_ref": "epyc-inference-research/docs/chapters/02-moe-optimization.md; handoffs/active/{harness-program.md,quantization-and-low-bit.md,speculative-decoding.md,routing-program.md,autokernel-akx-program.md}",
      "gap": "Findings either enrich existing active boxes (HARNESS-LOWBIT-TRACE-CENSUS-1) or serve as design/methodology context without a standalone missing engineering deliverable.",
      "operational_change": "Record durable knowledge notes and chapter/input cross-references in Stage 4 with zero extra backlog checkboxes.",
      "benefit_direction": "Preserves institutional knowledge and prevents repeating already-settled dead ends.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Knowledge-only prose update at Stage 4; zero inference/compute cost.",
      "closure_basis": "Every retained insight is non-actionable on its own or already owned by an existing active task."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "S01",
      "source_ref": "intake-3977 (2612.13386v1 Eq.4) + intake-4007 (2509.02753v1)",
      "implementation_ref": "llama.cpp@b50185a54 src/llama-graph.cpp:2704-2750, qwen4exp-fused.cpp, qwen35moe.cpp",
      "mechanism": "Token-level MoE routing mass rescale (alpha = sum(top-r)/sum(top-k_train)) + per-layer n_expert_used_il budget",
      "consumer": "Zen 5 CPU MoE decode (Qwen4-35B-A3B, Q38FN) and MI210 HIP topk-moe fusion",
      "application": "Env-gated token-alpha + router guards + Qwen n_expert_used_il wiring + CPU/MI210 6-control screens",
      "disposition": "actionable",
      "ledger_ids": [
        "D01-A1",
        "D01-A2",
        "D01-A7",
        "W1B-A1"
      ],
      "basis": "Verified norm overshoot in v13.1 build_moe_ffn & qwen4exp-fused.cpp and unwired existing n_expert_used_il(il) on Qwen builders."
    },
    {
      "scan_id": "S02",
      "source_ref": "intake-3977..3980 + intake-4007 (2509.02753v1)",
      "implementation_ref": "docs/chapters/02-moe-optimization.md; llama.cpp@b50185a54 deepseek41.cpp",
      "mechanism": "k>k_train extension, global alpha, DeepSeek sigmoid+bias analogue, LExI evolutionary allocator & H100 numbers",
      "consumer": "CPU/MI210 MoE optimization guidance & DS41F routing",
      "application": "Monitor k>k_train & KLD-proxy allocator; retain DS41F/chapter/composition notes; decline global-alpha grid, verbatim hook port, and H100 throughput transfer",
      "disposition": "context-only",
      "ledger_ids": [
        "D01-A3",
        "D01-A4",
        "D01-A5",
        "D01-A6",
        "D01-A8",
        "W1B-A2",
        "W1B-A3",
        "W1B-A4"
      ],
      "basis": "Global alpha difference (149 vs 150) is inside 5-item baseline noise; DS41F uses sigmoid+bias; H100 batch-16 does not transfer."
    },
    {
      "scan_id": "S03",
      "source_ref": "intake-3981 (llama.cpp#34534)",
      "implementation_ref": "llama.cpp@b50185a54 ggml/src/ggml-cuda/convert.cu, getrows.cu",
      "mechanism": "HIP packed 16-entry LUT lookups for IQ4_NL/IQ4_XS/MXFP4",
      "consumer": "MI210 gfx90a IQ4_XS/MXFP4 convert & IQ4_NL GET_ROWS",
      "application": "Port packed table16 lookups preserving unaligned-safe loads + BF16 fallback; certify TBO, 0 spills, and paired ABBA",
      "disposition": "actionable",
      "ledger_ids": [
        "D02-A1"
      ],
      "basis": "v13.1 convert.cu/getrows.cu do not use packed table16; gfx90a benefits from fewer global loads and VGPRs."
    },
    {
      "scan_id": "S04",
      "source_ref": "intake-3982 (llama.cpp#34472)",
      "implementation_ref": "llama.cpp@b50185a54 ggml/src/ggml-cpu/arch/x86/quants.c",
      "mechanism": "AVX512-VNNI memory-source broadcasts and hoisted activation addressing for IQ2_XXS/IQ2_XS/IQ1_M",
      "consumer": "Zen 5 EPYC CPU low-bit prefill",
      "application": "Linux GCC/Clang disassembly audit + paired Zen 5 pp512 ABBA screen",
      "disposition": "actionable",
      "ledger_ids": [
        "D02-A2"
      ],
      "basis": "PR measured MSVC only; must verify Linux GCC/Clang codegen before any port."
    },
    {
      "scan_id": "S05",
      "source_ref": "intake-3983 (llama.cpp#34498)",
      "implementation_ref": "llama.cpp@b50185a54 ggml/src/ggml-cuda/rope.cu, ggml/src/ggml-cpu/ops.cpp",
      "mechanism": "High-precision long-context RoPE phase (CPU double; GPU Cody-Waite double-float vs native FP64)",
      "consumer": "1M-2M certified QSA context paths on EPYC CPU and MI210 gfx90a",
      "application": "Independent d1M/d2M FP64 oracle + CPU double port + MI210 native-FP64 vs Cody-Waite comparison",
      "disposition": "actionable",
      "ledger_ids": [
        "D02-A3",
        "D02-A4"
      ],
      "basis": "v13.1 narrows phase to FP32 at 1M-2M while MI210 has full-rate FP64."
    },
    {
      "scan_id": "S06",
      "source_ref": "intake-3984 (llama.cpp#34480)",
      "implementation_ref": "llama.cpp@b50185a54 ggml/src/ggml-cuda/fattn-tile.cuh, src/llama-graph.cpp",
      "mechanism": "Bounded indexer re-pool after sequence edits + row-sparse FA scratch reservation sizing",
      "consumer": "v13.1 MI210 QSA 1M-2M & non-QSA row-list FA paths",
      "application": "Port bounded re-pool + boundary/edit equivalence tests + non-QSA reservation byte audit",
      "disposition": "actionable",
      "ledger_ids": [
        "D02-A5",
        "D02-A6",
        "D02-A7"
      ],
      "basis": "Wrap-Up #314 fixed initial 1M/2M VRAM, but bounded post-edit re-pool and boundary tests remain absent."
    },
    {
      "scan_id": "S07",
      "source_ref": "intake-3985 (llama.cpp#34538)",
      "implementation_ref": "llama.cpp@b50185a54 src/llama-sampler.cpp",
      "mechanism": "max-30 logit tail pre-filter + dynamic histogram partial sort in top_p/min_p",
      "consumer": "Zen 5 CPU sampler at Qwen4 V=248K",
      "application": "Audit served sampler chain and microbench vs v13.1 + OPT-83 AVX-512 softmax; hold AVX-512 port as monitor",
      "disposition": "actionable",
      "ledger_ids": [
        "D03-A1",
        "D03-A2"
      ],
      "basis": "v13.1 lacks max-30 pre-filter and OPT-83 is off by default; PR measured Apple M3 Max only."
    },
    {
      "scan_id": "S08",
      "source_ref": "intake-3986 (llama.cpp#34490)",
      "implementation_ref": "llama.cpp@b50185a54 tools/server/server-context.cpp",
      "mechanism": "First-user-message checkpoint exemption + pre-batch n_tokens_start prompt-end offset",
      "consumer": "llama-server multi-slot np>=4 shared-system-prompt reuse (KPF-15/64)",
      "application": "Run np=8 2-wave shared-prefix replay and port around KPF-15 if misses reproduce; monitor eviction follow-up",
      "disposition": "actionable",
      "ledger_ids": [
        "D03-A3",
        "D03-A4"
      ],
      "basis": "v13.1 server-context.cpp lacks both fixes; conflict with KPF-15/kv_reorder requires clean replay-first port."
    },
    {
      "scan_id": "S09",
      "source_ref": "intake-3987 (ExLlamaV3 v1.7.3 @ cfb17699ac7a)",
      "implementation_ref": "llama.cpp@b50185a54 src/models/dflash.cpp; handoffs/active/quantization-and-low-bit.md",
      "mechanism": "Confidence-calibrated dynamic draft sizing vs sysmem QSA offload & EXL3 trellis embedding table",
      "consumer": "INF-50 DFlash2 speculative decoding & INF-80 EXL3 port",
      "application": "Screen dynamic draft truncation vs fixed block size; decline PCIe QSA offload; retain trellis embedding note",
      "disposition": "actionable",
      "ledger_ids": [
        "D03-A5",
        "D03-A6",
        "D03-A7"
      ],
      "basis": "Dynamic truncation transfers cleanly to DFlash2 logits; MI210 already holds 1.95M QSA HBM-resident."
    },
    {
      "scan_id": "S10",
      "source_ref": "intake-3988 + intake-3989 (ReWiND blog + 2610.20865v1)",
      "implementation_ref": "llama.cpp@b50185a54 src/models/dflash.cpp:128-135, common/speculative.cpp:1725-1731",
      "mechanism": "Windowed draft attention (W=4096) + rotary index re-basing",
      "consumer": "INF-50 DFlash2 & native MTP drafters at long context",
      "application": "Monitor >=128K acceptance flatness & intake-2739 Windowed-MTP; decline RoPE re-basing",
      "disposition": "covered",
      "ledger_ids": [
        "D04-A1",
        "D04-A2",
        "D04-A3"
      ],
      "basis": "v13.1 already implements DFlash2 SWA-ring windowing and direct RoPE computation (re-basing is a vLLM table artifact)."
    },
    {
      "scan_id": "S11",
      "source_ref": "intake-3990 (ROCm UltraQuant spec-decode blog)",
      "implementation_ref": "llama.cpp@b50185a54 ggml/src/ggml-cuda/fattn-tile.cuh",
      "mechanism": "Hoisting query rotation once pre-op vs FP4 E2M1 KV & acceptance-pinning note",
      "consumer": "MI210 split-KV verify path & speculative replay methodology",
      "application": "Read-only audit of split-KV verify query rotation; decline FP4 KV; retain acceptance-pinning note",
      "disposition": "actionable",
      "ledger_ids": [
        "D04-A4",
        "D04-A5",
        "D04-A6"
      ],
      "basis": "Query rotation hoist transfers to gfx90a; MI210 lacks FP4 hardware and our q8_0 packed verify already exists."
    },
    {
      "scan_id": "S12",
      "source_ref": "intake-3991 (ROCm MOAT blog)",
      "implementation_ref": "epyc-root@b804b1e97 scripts/autokernel/reciprocal_source_preflight.py",
      "mechanism": "5 wave64 static fault rules (incl. -ffp-contract=fast) vs npx skill package",
      "consumer": "AutoKernel INF-06/INF-82 wave64 keep-gate",
      "application": "Add 5 wave64 checks + tests to static preflight; decline unpinned npx skill install",
      "disposition": "actionable",
      "ledger_ids": [
        "D04-A7",
        "D04-A8"
      ],
      "basis": "-ffp-contract=fast and ballot/shfl/warpSize checks directly protect gfx90a bit-exactness."
    },
    {
      "scan_id": "S13",
      "source_ref": "intake-1979 (magnitude@61035d0bb25b) + intake-3992 (inline) + intake-4006 (magnitude.dev/benchmarks)",
      "implementation_ref": "epyc-root@b804b1e97 scripts/autokernel/primitive_contracts.py",
      "mechanism": "Seismic chip-spec compiler & AVX-512 lowering (already present in repo) vs quarantined Dec 11 claims & NVIDIA/Apple benchmarks",
      "consumer": "AutoKernel analytic cost-model comparison on Zen 5",
      "application": "Bounded static inspection of Seismic AVX-512 lowering; monitor Dec 15 claims; decline NVFP4 rows & non-baseline usage",
      "disposition": "actionable",
      "ledger_ids": [
        "D05-A1",
        "D05-A4",
        "W1A-A1",
        "W1A-A2"
      ],
      "basis": "Seismic + AVX-512 code is already live at 61035d0bb25b; AMD path is Vulkan-only and benchmarks omit AMD/EPYC and baseline ratios."
    },
    {
      "scan_id": "S14",
      "source_ref": "intake-3993 (GCPU @ ef6cfbfdf996) + intake-3994 (Theory @ 221018c61d04)",
      "implementation_ref": "epyc-orchestrator src/repl_environment/exec_sandbox.py; handoffs/active/stack-lifecycle-program.md",
      "mechanism": "CoW sandbox forks (Linux userns+overlayfs+memfd equivalent) & persistent GPU turn scheduling; P-vs-NC manuscripts",
      "consumer": "epyc-orchestrator best-of-N patch sandboxing & warm multi-turn slot lifecycle",
      "application": "Prototype disposable userns+overlayfs+memfd candidate forks; monitor warm KV save/restore scheduling; Theory knowledge-only",
      "disposition": "actionable",
      "ledger_ids": [
        "D05-A2",
        "D05-A3",
        "D05-A5"
      ],
      "basis": "CPU-side CoW sandbox forks transfer cleanly without sm_80 CUDA lock-in; warm-turn GPU scheduler stays monitor pending scheduling overhead proof."
    },
    {
      "scan_id": "S15",
      "source_ref": "intake-3995 + intake-3996 (Qwen4-35B-A3B-Unbound v1.3) + intake-3997 + intake-3998 (Inkling-2-Mini-Base)",
      "implementation_ref": "epyc-orchestrator src/backends/repl_thinking_budget.py; handoffs/active/{harness-program.md,colab-training-program.md}",
      "mechanism": "Low-effort 21% empty-answer thinking-budget finding & retired looped-MoE base checkpoint",
      "consumer": "HARNESS-LOWBIT-TRACE-CENSUS-1 & INF-89 Colab queue",
      "application": "Add 21% empty-answer citation to existing census; monitor Inkling-2-Mini-Base unqueued; decline abliterated weights & NVFP4 GGUF port",
      "disposition": "context-only",
      "ledger_ids": [
        "D06-A1",
        "D06-A2",
        "D06-A3",
        "D06-A4",
        "D06-A5"
      ],
      "basis": "Orchestrator already has repl_thinking_budget + HARNESS-LOWBIT-TRACE-CENSUS-1; abliterated weights fail SEC-GGUF; Inkling-2-Mini retired Dec 10."
    },
    {
      "scan_id": "S16",
      "source_ref": "intake-3999 (blocked 429) + intake-4000 (DeepInfra Drex Max v2) + intake-4001 (inline) + intake-4002 (claude-memory-bridge@b128c562988e)",
      "implementation_ref": "handoffs/active/{routing-program.md,memory-program.md}; scripts/vidya/adapters/repl_retrieval_eval.py",
      "mechanism": "27B hybrid + 255-way calibrated decision readout head (API-only FP4) & BM25F field weighting vs MCP/dream memory server",
      "consumer": "MemRL escalation calibration & REPL raw-log hybrid retrieval",
      "application": "Offline BM25F field-weight arm in REPL eval; fold Drex v2 into M2 Bison-1 monitor + Brier/ECE note; decline Heatmap & whole MCP/dream stack",
      "disposition": "actionable",
      "ledger_ids": [
        "D07-A1",
        "D07-A2",
        "D07-A3",
        "D07-A4",
        "D07-A5"
      ],
      "basis": "BM25F field weighting is a cheap offline arm on existing eval; Drex v2 is API-only FP4 and Heatmap is quarantined."
    },
    {
      "scan_id": "S17",
      "source_ref": "intake-4003 + intake-4004 + intake-4005 (OpenAI Eval Guides)",
      "implementation_ref": "epyc-root@b804b1e97 tests/skills/, scripts/vidya/adapters/skillbank_ab.py, handoffs/active/{eval-tower-program.md,harness-program.md}",
      "mechanism": "Explicit/implicit/negative skill-trigger eval + failure-trace-to-regression promotion vs already-covered EDD/judge calibration",
      "consumer": ".claude/skills (incl. research-intake) & REPL trace regression suite",
      "application": "Build skill-trigger CSV/trace scorer + failure-trace regression promoter; monitor efficiency/verbosity controls; decline duplicate EDD & Codex harness",
      "disposition": "actionable",
      "ledger_ids": [
        "D08-A1",
        "D08-A2",
        "D08-A3",
        "D08-A4",
        "D08-A5",
        "D08-A6"
      ],
      "basis": "tests/skills currently covers only structural/fixture checks, lacking behavioral trigger FP/FN scoring and failed-trace regression promotion."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "D01-A1",
      "source": "intake-3977 (D01-A1)",
      "action": "Env-gated (LLAMA_MOE_TOKEN_ALPHA_KTRAIN) ~15-line build_moe_ffn token-alpha patch; KLD vs k_train baseline + A/A floor at r in {4,6} on Qwen4-35B-A3B/Q38FN CPU, plain reduction vs token alpha, plus tg A/B; patch or disable qwen4exp-fused.cpp path.",
      "terminal_mapping": "P1 / MOE-TOKEN-ALPHA-CPU-SCREEN-1"
    },
    {
      "ledger_id": "D01-A2",
      "source": "intake-3977 (D01-A2)",
      "action": "On gfx90a verify HIP topk-moe fusion still fires at r==k_train and with alpha on; B=1 tg128 cost at k=8/12/16.",
      "terminal_mapping": "P1 / MOE-TOKEN-ALPHA-MI210-FUSION-SCREEN-1"
    },
    {
      "ledger_id": "D01-A3",
      "source": "intake-3978 (D01-A3)",
      "action": "k>k_train (12/16) + token alpha quality arm.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D01-A4",
      "source": "intake-3977 (D01-A4)",
      "action": "DS41F sigmoid+bias token-alpha analogue (unbiased mass over biased selection) for CPU k-reduction.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D01-A5",
      "source": "intake-3977 (D01-A5)",
      "action": "Global alpha grid search.",
      "terminal_mapping": "decline: global alpha grid search overturned (149 vs 150 inside 5-item baseline noise; token-level alpha dominates)"
    },
    {
      "ledger_id": "D01-A6",
      "source": "intake-3977 (D01-A6)",
      "action": "Add renormalization-overshoot caveat + token-alpha pointer to expert-reduction section.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D01-A7",
      "source": "intake-3977 (D01-A7)",
      "action": "Guard token alpha off for l1+RMSNorm (Gemma4) and norm_w=false models inside the A1 patch.",
      "terminal_mapping": "P1 / MOE-TOKEN-ALPHA-CPU-SCREEN-1"
    },
    {
      "ledger_id": "D01-A8",
      "source": "intake-3980 (D01-A8)",
      "action": "Port community hook verbatim.",
      "terminal_mapping": "decline: verbatim SGLang hook port invalid for llama.cpp graph and DeepSeek sigmoid+bias routers"
    },
    {
      "ledger_id": "D02-A1",
      "source": "intake-3981 (D02-A1)",
      "action": "Adapt packed table16 to champion convert.cu and IQ4_NL GET_ROWS; retain unaligned-safe loads and BF16 fallback; separately estimate IQ4_XS/MXFP4 GET_ROWS enablement.",
      "terminal_mapping": "P2 / HIP-TABLE16-IQ4XS-CONVERT-1"
    },
    {
      "ledger_id": "D02-A2",
      "source": "intake-3982 (D02-A2)",
      "action": "Map executed IQ2_XXS/IQ2_XS/IQ1_M matrix consumers and compare full-loop compiler output for excess GPR broadcasts/address arithmetic; estimate tiled-backend integration separately.",
      "terminal_mapping": "P4 / CPU-IQ2-VNNI-CODEGEN-SCREEN-1"
    },
    {
      "ledger_id": "D02-A3",
      "source": "intake-3983 (D02-A3)",
      "action": "Add independent double phase/rotation oracle at 1M and 2M; adapt CPU double generation through scalar, MRoPE, AVX512 fast cache and fused callers without narrowing phase to float.",
      "terminal_mapping": "P2 / ROPE-1M-PHASE-PRECISION-1"
    },
    {
      "ledger_id": "D02-A4",
      "source": "intake-3983 (D02-A4)",
      "action": "Prepare native-FP64 and double-float gfx90a RoPE variants including champion fused implementations; compare precision/resources before timing.",
      "terminal_mapping": "P2 / ROPE-1M-PHASE-PRECISION-1"
    },
    {
      "ledger_id": "D02-A5",
      "source": "intake-3984 (D02-A5)",
      "action": "Bound champion rebuilt-block gather/pool/norm/RoPE after sequence remove/copy/restore, preserving idxk cache, stream isolation and ordering.",
      "terminal_mapping": "P3 / QSA-BOUNDED-REPOOL-1"
    },
    {
      "ledger_id": "D02-A6",
      "source": "intake-3984 (D02-A6)",
      "action": "Trace reservation/dispatch bytes for generic non-QSA row lists with quantized/asymmetric KV and prefill/verify query counts; prepare per-context fallback only for demonstrated uncovered full-cache conversion routes.",
      "terminal_mapping": "P3 / QSA-BOUNDED-REPOOL-1"
    },
    {
      "ledger_id": "D02-A7",
      "source": "intake-3984 (D02-A7)",
      "action": "Translate one/all/empty selected-row and top-k boundary cases to champion interfaces; add chunk tail and forced edit/re-pool equivalence cases.",
      "terminal_mapping": "P3 / QSA-BOUNDED-REPOOL-1"
    },
    {
      "ledger_id": "D03-A1",
      "source": "intake-3985 (D03-A1)",
      "action": "Microbench PR #34538 top_p/min_p at V=248-262K on Zen 5 vs v13.1 incl. OPT-83 AVX-512 softmax; first confirm served chain uses top_p without top_k",
      "terminal_mapping": "P4 / CPU-TOPP-PREFILTER-BENCH-1"
    },
    {
      "ledger_id": "D03-A2",
      "source": "intake-3985 (D03-A2)",
      "action": "Port max-30 tail pre-filter as AVX-512 min/max scan on top of OPT-83 (not the PR's SSE2 path)",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D03-A3",
      "source": "intake-3986 (D03-A3)",
      "action": "Replay np=8 shared-system-prompt waves on v13.1 and count cache_n misses like PR test (147 vs 104/108); port first_user exemption + n_tokens_start prompt-end match if reproduced",
      "terminal_mapping": "P3 / KPF-FIRSTUSER-CKPT-REPLAY-1"
    },
    {
      "ledger_id": "D03-A4",
      "source": "intake-3986 (D03-A4)",
      "action": "Track reviewer's follow-up on make-room eviction keeping oldest checkpoint under small --ctx-checkpoints",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D03-A5",
      "source": "intake-3987 (D03-A5)",
      "action": "Screen ExLlamaV3 DraftConfidenceCalibrator-style confidence truncation against INF-50 DFlash2 fixed block size using drafter logit score",
      "terminal_mapping": "P5 / DF2-CONFIDENCE-TRUNC-SCREEN-1"
    },
    {
      "ledger_id": "D03-A6",
      "source": "intake-3987 (D03-A6)",
      "action": "Sysmem (hipHostRegister mapped) QSA/DSA KV offload for >HBM contexts",
      "terminal_mapping": "decline: sysmem QSA/DSA PCIe offload ~60x slower than HBM2e; MI210 already certifies 1.95M resident QSA"
    },
    {
      "ledger_id": "D03-A7",
      "source": "intake-3987 (D03-A7)",
      "action": "Mine ngram_codec/embedding.py for INF-80 EXL3 port embedding-table handling",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D04-A1",
      "source": "intake-3988 (D04-A1)",
      "action": "Screen DFlash2 acceptance flatness on v13.1 27B at 8k/64k/128K (np=1 and np=4), reading existing tok/s+accept logs before any new row; confirm SWA-ring drafter holds acceptance",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D04-A2",
      "source": "intake-3988 (D04-A2)",
      "action": "Port ReWiND rotary re-basing into llama.cpp drafters",
      "terminal_mapping": "decline: ReWiND rotary re-basing fixes vLLM fixed-size lookup table only; llama.cpp computes RoPE directly"
    },
    {
      "ledger_id": "D04-A3",
      "source": "intake-3989 (D04-A3)",
      "action": "Ingest Windowed-MTP arXiv:2607.21535 to check whether our MTP (Qwen3.6/3.8 MTP) draft path pays a full-context draft-KV tax at long ctx",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D04-A4",
      "source": "intake-3990 (D04-A4)",
      "action": "Audit whether the gv_fattn verify path applies k_rot/Hadamard query rotation per KV partition (split-KV) rather than once; if so, hoist to a single pre-op",
      "terminal_mapping": "P5 / VERIFY-QUERY-ROT-HOIST-AUDIT-1"
    },
    {
      "ledger_id": "D04-A5",
      "source": "intake-3990 (D04-A5)",
      "action": "FP4 E2M1/UE8M0 4-bit KV on MI210",
      "terminal_mapping": "decline: FP4 E2M1 KV unsupported on gfx90a CDNA2 and only pays off at concurrency >=32"
    },
    {
      "ledger_id": "D04-A6",
      "source": "intake-3990 (D04-A6)",
      "action": "Adopt acceptance-pinning methodology note: when replaying synthetic-payload traces, pin acceptance from a real-text measurement and report it as pin, not result",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D04-A7",
      "source": "intake-3991 (D04-A7)",
      "action": "Add MOAT wave64 fault patterns (uint32 ballot cast, over-wide __shfl width clamp, warpSize-sized arrays, __HIP_PLATFORM_AMD__ before hip_runtime.h, -ffp-contract=fast cross-expression FMA vs bit-exact tests) to the advisory wave64 static check",
      "terminal_mapping": "P6 / AKX-MOAT-WAVE64-GUARD-1"
    },
    {
      "ledger_id": "D04-A8",
      "source": "intake-3991 (D04-A8)",
      "action": "Install moat-cuda-to-rocm skill via npx / adopt MOAT pipeline",
      "terminal_mapping": "decline: unpinned third-party npx MOAT skill violates supply-chain pinning; rules extracted directly"
    },
    {
      "ledger_id": "D05-A1",
      "source": "intake-1979 (D05-A1)",
      "action": "Screen pinned Seismic compiler legality, emitted Vulkan and CPU code for a representative current quant and compare against v13.1 on matched correctness and workload; inspect device capabilities first.",
      "terminal_mapping": "P6 / AKX-MOAT-WAVE64-GUARD-1"
    },
    {
      "ledger_id": "D05-A2",
      "source": "intake-3993 (D05-A2)",
      "action": "Instrument resident KV versus existing slot save/restore across warm multi-turn requests, then scope a HIP graph/scheduler prototype only if host scheduling is material.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D05-A3",
      "source": "intake-3993 (D05-A3)",
      "action": "Prototype disposable Linux userns plus overlayfs candidate forks with memfd for transient payloads; compare worktree and existing isolation on realistic best-of-N tests, cleanup and escape controls.",
      "terminal_mapping": "P7 / HARNESS-COW-SANDBOX-FORK-1"
    },
    {
      "ledger_id": "D05-A4",
      "source": "intake-3992 (D05-A4)",
      "action": "Recheck the original thread and release claims against an immutable source and measured matched benchmarks.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D05-A5",
      "source": "intake-3994 (D05-A5)",
      "action": "Retain the mathematical manuscripts as background; no inference change follows from inspected source.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D06-A1",
      "source": "intake-3995 (D06-A1)",
      "action": "Add Unbound's 21%-empty-at-low-effort figure as a corroborating citation in the HARNESS-LOWBIT-TRACE-CENSUS-1 inputs; no new run.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D06-A2",
      "source": "intake-3995 (D06-A2)",
      "action": "Serve or evaluate Unbound weights.",
      "terminal_mapping": "decline: abliterated community Unbound weights fail supply-chain GGUF / Lexotomy tool-safety posture"
    },
    {
      "ledger_id": "D06-A3",
      "source": "intake-3996 (D06-A3)",
      "action": "Download or evaluate Unbound GGUF.",
      "terminal_mapping": "decline: Unbound GGUF declined under supply-chain GGUF / Lexotomy supply-chain posture"
    },
    {
      "ledger_id": "D06-A4",
      "source": "intake-3997 (D06-A4)",
      "action": "Optional Colab research base for character/post-training experiments.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D06-A5",
      "source": "intake-3998 (D06-A5)",
      "action": "Port NVFP4/MXFP8 checkpoint to GGUF for MI210/EPYC.",
      "terminal_mapping": "decline: NVFP4/MXFP8 Inkling-2-Mini-Base weights lack native gfx90a path and Inkling-2-Mini retired Dec 10"
    },
    {
      "ledger_id": "D07-A1",
      "source": "intake-4000 (D07-A1)",
      "action": "Fold Drex Max v2 into the existing M2 monitor with Bison-1 (intake-3174); reopen on same trigger (non-causal full-attn gate / native /v1/systemone).",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D07-A2",
      "source": "intake-4000 (D07-A2)",
      "action": "Use calibration (Brier/ECE) as the comparator metric for the MemRL escalation gate; do not adopt Drex as a router.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D07-A3",
      "source": "intake-4001 (D07-A3)",
      "action": "Per-file repo triage with decision model.",
      "terminal_mapping": "decline: promoter Heatmap scan claims remain quarantined/unverified without precision/recall or public tool"
    },
    {
      "ledger_id": "D07-A4",
      "source": "intake-4002 (D07-A4)",
      "action": "Optional cheap offline screen: add BM25F field weights (aliases/title/answers over body) arm to the REPL raw-log hybrid eval.",
      "terminal_mapping": "P7 / MEM-BM25F-FIELD-WEIGHT-SCREEN-1"
    },
    {
      "ledger_id": "D07-A5",
      "source": "intake-4002 (D07-A5)",
      "action": "Whole component adoption (MCP server, LLM dream).",
      "terminal_mapping": "decline: whole claude-memory-bridge MCP/LLM-dream stack duplicates existing memory program without eval"
    },
    {
      "ledger_id": "D08-A1",
      "source": "intake-4005 (D08-A1)",
      "action": "Build a skill-trigger eval for .claude/skills (start with research-intake): CSV of id,should_trigger,prompt with explicit/implicit/contextual/negative rows, scored from captured session event traces; report false-positive and false-negative trigger rate per skill.",
      "terminal_mapping": "P7 / EVL-SKILL-TRIGGER-AND-REGRESSION-1"
    },
    {
      "ledger_id": "D08-A2",
      "source": "intake-4005 (D08-A2)",
      "action": "Add process/efficiency deterministic checks for skill runs: expected command order, command-count thrash ceiling, token budget from trace, and git-status cleanliness allowlist after the run.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D08-A3",
      "source": "intake-4004 (D08-A3)",
      "action": "Define a failure-trace to regression-case promotion step: any REPL/skill trace flagged failed gets a manual-fix record appended to a fixed regression CSV (id, source trace sha, check).",
      "terminal_mapping": "P7 / EVL-SKILL-TRIGGER-AND-REGRESSION-1"
    },
    {
      "ledger_id": "D08-A4",
      "source": "intake-4003 (D08-A4)",
      "action": "Add judge length/verbosity-bias control (length-matched pair audit) next to EVL14-JUDGE-ORDER-SWAP-AUDIT-1.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D08-A5",
      "source": "intake-4003 (D08-A5)",
      "action": "Re-implement generic eval-driven-development, human-agreement calibration, tool-selection/data-precision evals.",
      "terminal_mapping": "decline: generic EDD, judge human-agreement calibration, and tool-eval patterns already covered in eval-tower-program"
    },
    {
      "ledger_id": "D08-A6",
      "source": "intake-4005 (D08-A6)",
      "action": "Port the Codex-specific harness (codex exec --json, --output-schema).",
      "terminal_mapping": "decline: Codex-specific JSON/schema harness non-transferable to Claude Code skill runner"
    },
    {
      "ledger_id": "W1A-A1",
      "source": "intake-4006 (W1A-A1)",
      "action": "Do not use this page as a baseline; any Magnitude-vs-v13.1 comparison must be self-measured on MI210/EPYC.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "W1A-A2",
      "source": "intake-4006 (W1A-A2)",
      "action": "Decline treating NVFP4 rows as relevant; MI210 has no native FP4/FP8.",
      "terminal_mapping": "decline: NVFP4 consumer-NVIDIA benchmark rows inapplicable to MI210 CDNA2 (no FP4/FP8)"
    },
    {
      "ledger_id": "W1B-A1",
      "source": "intake-4007 (W1B-A1)",
      "action": "Cheap screen: wire n_expert_used_il into qwen3moe/qwen35moe builders in an experimental branch and run a hand-set non-uniform top-k GGUF array vs uniform r at equal sum, with and without token alpha, KLD vs baseline.",
      "terminal_mapping": "P1 / MOE-TOKEN-ALPHA-CPU-SCREEN-1"
    },
    {
      "ledger_id": "W1B-A2",
      "source": "intake-4007 (W1B-A2)",
      "action": "Replace LExI's synthetic-Gaussian Frobenius proxy with a KLD/real-activation per-layer sensitivity sweep before the evolutionary/greedy allocator.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "W1B-A3",
      "source": "intake-4007 (W1B-A3)",
      "action": "Treat LExI as the allocation layer and token alpha as the correction layer in one combined arm; test only on Qwen-family renormalizing models, not Gemma4.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "W1B-A4",
      "source": "intake-4007 (W1B-A4)",
      "action": "Adopt LExI throughput numbers as expectations for our hardware.",
      "terminal_mapping": "decline: H100 batch-16 vLLM throughput numbers do not transfer to bandwidth-bound MI210/EPYC decode"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Perform research-intake on these sources (Dec 13 Sunday morning brief, 30 submitted sources + 2 inline threads). Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "All 30 submitted sources deduped (1 re-encounter intake-1979 + 29 new intake-3977..4005) plus 2 Stage-2b Wave-1 expansions (intake-4006..4007) dived across 10 multi-provider deep dives; every verified opportunity grounded into P1-P7, M1-M4, and K1."
    }
  ],
  "outcome_reviews": {
    "D01-A1": {
      "required_outcome": "Env-gated (LLAMA_MOE_TOKEN_ALPHA_KTRAIN) ~15-line build_moe_ffn token-alpha patch; KLD vs k_train baseline + A/A floor at r in {4,6} on Qwen4-35B-A3B/Q38FN CPU, plain reduction vs token alpha, plus tg A/B; patch or disable qwen4exp-fused.cpp path.",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['MOE-TOKEN-ALPHA-CPU-SCREEN-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "MOE-TOKEN-ALPHA-CPU-SCREEN-1",
          "task_text": "- [ ] **MOE-TOKEN-ALPHA-CPU-SCREEN-1** [inference] Implement env-gated LLAMA_MOE_TOKEN_ALPHA_KTRAIN token-level routing mass rescale (alpha = sum(top-r)/sum(top-k_train), shared expert untouched, guarded OFF for Gemma4/l1+RMSNorm/norm_w=false/DeepSeek-sigmoid) in both build_moe_ffn and qwen4exp-fused.cpp plus wire existing hparams.n_expert_used_il(il) into qwen3moe/qwen35moe/qwen3next, and run a 6-control Zen 5 CPU screen at r in {4,6} (uniform and hand-set non-uniform array) on Qwen4-35B-A3B and Qwen3.8-Flash-Next measuring KLD vs A/A floor, Tool-JSON accuracy, and paired ABBA tg.",
          "acceptance": "Env-gated LLAMA_MOE_TOKEN_ALPHA_KTRAIN patch passes alpha=1 bit-exact unit parity on v13.1 and Zen 5 CPU 6-control receipt files GO (>=1.10x tg, KLD<=0.005, Tool-JSON drop<=2 pp) or DROP on Qwen4-35B-A3B and Q38FN."
        }
      ]
    },
    "D01-A2": {
      "required_outcome": "On gfx90a verify HIP topk-moe fusion still fires at r==k_train and with alpha on; B=1 tg128 cost at k=8/12/16.",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['MOE-TOKEN-ALPHA-MI210-FUSION-SCREEN-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "MOE-TOKEN-ALPHA-MI210-FUSION-SCREEN-1",
          "task_text": "- [ ] **MOE-TOKEN-ALPHA-MI210-FUSION-SCREEN-1** [inference] Verify HIP topk-moe fusion still fires on MI210 gfx90a at r==k_train (zero regression OFF) and with LLAMA_MOE_TOKEN_ALPHA_KTRAIN ON, and run a bounded B=1/B=4 tg128 and KLD screen across k in {4,6,8,12,16} on Qwen4-35B-A3B-Q4_K_M.",
          "acceptance": "MI210 rocprofv3 confirms HIP topk-moe fusion intact at r==k_train and paired B=1/B=4 ABBA receipt records tg128 and KLD across k in {4,6,8,12,16} on Qwen4-35B-A3B-Q4_K_M."
        }
      ]
    },
    "D01-A3": {
      "required_outcome": "k>k_train (12/16) + token alpha quality arm.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D01-A4": {
      "required_outcome": "DS41F sigmoid+bias token-alpha analogue (unbiased mass over biased selection) for CPU k-reduction.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D01-A5": {
      "required_outcome": "Global alpha grid search.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: global alpha grid search overturned (149 vs 150 inside 5-item baseline noise; token-level alpha dominates): grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D01-A6": {
      "required_outcome": "Add renormalization-overshoot caveat + token-alpha pointer to expert-reduction section.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D01-A7": {
      "required_outcome": "Guard token alpha off for l1+RMSNorm (Gemma4) and norm_w=false models inside the A1 patch.",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['MOE-TOKEN-ALPHA-CPU-SCREEN-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "MOE-TOKEN-ALPHA-CPU-SCREEN-1",
          "task_text": "- [ ] **MOE-TOKEN-ALPHA-CPU-SCREEN-1** [inference] Implement env-gated LLAMA_MOE_TOKEN_ALPHA_KTRAIN token-level routing mass rescale (alpha = sum(top-r)/sum(top-k_train), shared expert untouched, guarded OFF for Gemma4/l1+RMSNorm/norm_w=false/DeepSeek-sigmoid) in both build_moe_ffn and qwen4exp-fused.cpp plus wire existing hparams.n_expert_used_il(il) into qwen3moe/qwen35moe/qwen3next, and run a 6-control Zen 5 CPU screen at r in {4,6} (uniform and hand-set non-uniform array) on Qwen4-35B-A3B and Qwen3.8-Flash-Next measuring KLD vs A/A floor, Tool-JSON accuracy, and paired ABBA tg.",
          "acceptance": "Env-gated LLAMA_MOE_TOKEN_ALPHA_KTRAIN patch passes alpha=1 bit-exact unit parity on v13.1 and Zen 5 CPU 6-control receipt files GO (>=1.10x tg, KLD<=0.005, Tool-JSON drop<=2 pp) or DROP on Qwen4-35B-A3B and Q38FN."
        }
      ]
    },
    "D01-A8": {
      "required_outcome": "Port community hook verbatim.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: verbatim SGLang hook port invalid for llama.cpp graph and DeepSeek sigmoid+bias routers: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D02-A1": {
      "required_outcome": "Adapt packed table16 to champion convert.cu and IQ4_NL GET_ROWS; retain unaligned-safe loads and BF16 fallback; separately estimate IQ4_XS/MXFP4 GET_ROWS enablement.",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['HIP-TABLE16-IQ4XS-CONVERT-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "HIP-TABLE16-IQ4XS-CONVERT-1",
          "task_text": "- [ ] **HIP-TABLE16-IQ4XS-CONVERT-1** [inference] Port upstream PR #34534 packed table16 lookups to v13.1 ggml/src/ggml-cuda/convert.cu (IQ4_NL/IQ4_XS/MXFP4) and getrows.cu (IQ4_NL, preserving unaligned-safe loads and BF16 fallback), verify test-backend-ops bit-exactness, rocprofv3 VGPR/load counts, and paired MI210 ABBA pp512/get_rows (GO >=2% with 0 spills, else DROP).",
          "acceptance": "MI210 test-backend-ops passes with 0 spills and paired ABBA receipt reports VGPR/global-load delta and pp512/get_rows speedup (>=2% to GO, else DROP) plus separate estimate for IQ4_XS/MXFP4 GET_ROWS."
        }
      ]
    },
    "D02-A2": {
      "required_outcome": "Map executed IQ2_XXS/IQ2_XS/IQ1_M matrix consumers and compare full-loop compiler output for excess GPR broadcasts/address arithmetic; estimate tiled-backend integration separately.",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['CPU-IQ2-VNNI-CODEGEN-SCREEN-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-IQ2-VNNI-CODEGEN-SCREEN-1",
          "task_text": "- [ ] **CPU-IQ2-VNNI-CODEGEN-SCREEN-1** [inference] Inspect Linux GCC/Clang disassembly of v13.1 ggml/src/ggml-cpu/arch/x86/quants.c AVX512-VNNI IQ2_XXS/IQ2_XS/IQ1_M microkernels against PR #34472 memory-source broadcasts and hoisted activation addressing, and run a paired Zen 5 pp512 ABBA screen (GO >=3% pp512 with bit-exact PPL, else DROP as MSVC-only).",
          "acceptance": "Disassembly confirms whether Linux GCC/Clang already emits memory-source vpbroadcastd and paired Zen 5 pp512 ABBA files GO (>=3%, bit-exact) or DROP verdict."
        }
      ]
    },
    "D02-A3": {
      "required_outcome": "Add independent double phase/rotation oracle at 1M and 2M; adapt CPU double generation through scalar, MRoPE, AVX512 fast cache and fused callers without narrowing phase to float.",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['ROPE-1M-PHASE-PRECISION-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "ROPE-1M-PHASE-PRECISION-1",
          "task_text": "- [ ] **ROPE-1M-PHASE-PRECISION-1** [inference] Build an independent FP64 RoPE phase/rotation oracle at d1M and d2M, port PR #34498 CPU double RoPE phase generation (scalar/MRoPE/AVX512 cache/fused callers without narrowing), and compare native full-rate FP64 vs 72-bit Cody-Waite double-float RoPE on MI210 gfx90a (including fused callers) for 1M/2M KLD, NIAH parity, and kernel latency (<=1% overhead, 0 spills).",
          "acceptance": "d1M/d2M FP64 RoPE oracle verifies phase precision; CPU double path and winning gfx90a path (native FP64 vs Cody-Waite) pass TBO with 0 spills and <=1% latency delta on Qwen4-35B-A3B 1M/2M."
        }
      ]
    },
    "D02-A4": {
      "required_outcome": "Prepare native-FP64 and double-float gfx90a RoPE variants including champion fused implementations; compare precision/resources before timing.",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['ROPE-1M-PHASE-PRECISION-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "ROPE-1M-PHASE-PRECISION-1",
          "task_text": "- [ ] **ROPE-1M-PHASE-PRECISION-1** [inference] Build an independent FP64 RoPE phase/rotation oracle at d1M and d2M, port PR #34498 CPU double RoPE phase generation (scalar/MRoPE/AVX512 cache/fused callers without narrowing), and compare native full-rate FP64 vs 72-bit Cody-Waite double-float RoPE on MI210 gfx90a (including fused callers) for 1M/2M KLD, NIAH parity, and kernel latency (<=1% overhead, 0 spills).",
          "acceptance": "d1M/d2M FP64 RoPE oracle verifies phase precision; CPU double path and winning gfx90a path (native FP64 vs Cody-Waite) pass TBO with 0 spills and <=1% latency delta on Qwen4-35B-A3B 1M/2M."
        }
      ]
    },
    "D02-A5": {
      "required_outcome": "Bound champion rebuilt-block gather/pool/norm/RoPE after sequence remove/copy/restore, preserving idxk cache, stream isolation and ordering.",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['QSA-BOUNDED-REPOOL-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "QSA-BOUNDED-REPOOL-1",
          "task_text": "- [ ] **QSA-BOUNDED-REPOOL-1** [inference] Port PR #34480 bounded indexer re-pool after sequence remove/copy/restore onto v13.1 QSA (preserving idxk cache, stream isolation, and ordering), audit non-QSA row-list FA scratch reservation bytes with quantized/asymmetric KV, and add boundary unit/parity tests for 1/all/empty selected rows, chunk tails, and forced edit/re-pool equivalence.",
          "acceptance": "v13.1 bounded QSA re-pool preserves idxk cache and stream isolation, passes all boundary/edit-equivalence tests on CPU and MI210, and records non-QSA row-list reservation byte audit."
        }
      ]
    },
    "D02-A6": {
      "required_outcome": "Trace reservation/dispatch bytes for generic non-QSA row lists with quantized/asymmetric KV and prefill/verify query counts; prepare per-context fallback only for demonstrated uncovered full-cache conversion routes.",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['QSA-BOUNDED-REPOOL-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "QSA-BOUNDED-REPOOL-1",
          "task_text": "- [ ] **QSA-BOUNDED-REPOOL-1** [inference] Port PR #34480 bounded indexer re-pool after sequence remove/copy/restore onto v13.1 QSA (preserving idxk cache, stream isolation, and ordering), audit non-QSA row-list FA scratch reservation bytes with quantized/asymmetric KV, and add boundary unit/parity tests for 1/all/empty selected rows, chunk tails, and forced edit/re-pool equivalence.",
          "acceptance": "v13.1 bounded QSA re-pool preserves idxk cache and stream isolation, passes all boundary/edit-equivalence tests on CPU and MI210, and records non-QSA row-list reservation byte audit."
        }
      ]
    },
    "D02-A7": {
      "required_outcome": "Translate one/all/empty selected-row and top-k boundary cases to champion interfaces; add chunk tail and forced edit/re-pool equivalence cases.",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['QSA-BOUNDED-REPOOL-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "QSA-BOUNDED-REPOOL-1",
          "task_text": "- [ ] **QSA-BOUNDED-REPOOL-1** [inference] Port PR #34480 bounded indexer re-pool after sequence remove/copy/restore onto v13.1 QSA (preserving idxk cache, stream isolation, and ordering), audit non-QSA row-list FA scratch reservation bytes with quantized/asymmetric KV, and add boundary unit/parity tests for 1/all/empty selected rows, chunk tails, and forced edit/re-pool equivalence.",
          "acceptance": "v13.1 bounded QSA re-pool preserves idxk cache and stream isolation, passes all boundary/edit-equivalence tests on CPU and MI210, and records non-QSA row-list reservation byte audit."
        }
      ]
    },
    "D03-A1": {
      "required_outcome": "Microbench PR #34538 top_p/min_p at V=248-262K on Zen 5 vs v13.1 incl. OPT-83 AVX-512 softmax; first confirm served chain uses top_p without top_k",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['CPU-TOPP-PREFILTER-BENCH-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-TOPP-PREFILTER-BENCH-1",
          "task_text": "- [ ] **CPU-TOPP-PREFILTER-BENCH-1** [inference] Audit served orchestrator/server sampler chains for top_p/min_p without top_k at V=248K (Qwen4) and microbench PR #34538 max-30 logit tail pre-filter + dynamic histogram partial sort against v13.1 (including OPT-83 AVX-512 softmax) on Zen 5 (GO >=0.3 ms/tok saved on served chain, else DROP).",
          "acceptance": "Audit confirms whether served chains run top_p/min_p without top_k at V=248K and Zen 5 microbench files GO (>=0.3 ms/tok saved vs v13.1/OPT-83) or DROP."
        }
      ]
    },
    "D03-A2": {
      "required_outcome": "Port max-30 tail pre-filter as AVX-512 min/max scan on top of OPT-83 (not the PR's SSE2 path)",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D03-A3": {
      "required_outcome": "Replay np=8 shared-system-prompt waves on v13.1 and count cache_n misses like PR test (147 vs 104/108); port first_user exemption + n_tokens_start prompt-end match if reproduced",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['KPF-FIRSTUSER-CKPT-REPLAY-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KPF-FIRSTUSER-CKPT-REPLAY-1",
          "task_text": "- [ ] **KPF-FIRSTUSER-CKPT-REPLAY-1** [inference] Replay an np=8 shared-system-prompt two-wave workload on v13.1 server-context.cpp counting cache_n prefix misses (PR #34490 test shape); if misses reproduce, port first-user checkpoint exemption and pre-batch n_tokens_start near_prompt_end check around our KPF-15/kv_reorder junction and verify 5/5 prefix hits with zero regression.",
          "acceptance": "np=8 shared-system-prompt 2-wave replay measures cache_n misses on v13.1; if >0, ported first-user + pre-batch prompt-end checkpoint fix clears 5/5 hits and KPF regression tests."
        }
      ]
    },
    "D03-A4": {
      "required_outcome": "Track reviewer's follow-up on make-room eviction keeping oldest checkpoint under small --ctx-checkpoints",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D03-A5": {
      "required_outcome": "Screen ExLlamaV3 DraftConfidenceCalibrator-style confidence truncation against INF-50 DFlash2 fixed block size using drafter logit score",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['DF2-CONFIDENCE-TRUNC-SCREEN-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "DF2-CONFIDENCE-TRUNC-SCREEN-1",
          "task_text": "- [ ] **DF2-CONFIDENCE-TRUNC-SCREEN-1** [inference] Screen ExLlamaV3 v1.7.3 DraftConfidenceCalibrator-style early draft truncation using existing DFlash2 drafter logit confidence scores against fixed block size on Qwen4-35B-A3B (6-control held-out prompt split; GO >=2% paired tok/s at 0 greedy token divergence, else DROP).",
          "acceptance": "Held-out calibration + paired ABBA receipt compares dynamic confidence truncation vs fixed DFlash2 block size on Qwen4-35B-A3B with GO (>=2% tok/s, bit-exact greedy) or DROP."
        }
      ]
    },
    "D03-A6": {
      "required_outcome": "Sysmem (hipHostRegister mapped) QSA/DSA KV offload for >HBM contexts",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: sysmem QSA/DSA PCIe offload ~60x slower than HBM2e; MI210 already certifies 1.95M resident QSA: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D03-A7": {
      "required_outcome": "Mine ngram_codec/embedding.py for INF-80 EXL3 port embedding-table handling",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D04-A1": {
      "required_outcome": "Screen DFlash2 acceptance flatness on v13.1 27B at 8k/64k/128K (np=1 and np=4), reading existing tok/s+accept logs before any new row; confirm SWA-ring drafter holds acceptance",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D04-A2": {
      "required_outcome": "Port ReWiND rotary re-basing into llama.cpp drafters",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: ReWiND rotary re-basing fixes vLLM fixed-size lookup table only; llama.cpp computes RoPE directly: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D04-A3": {
      "required_outcome": "Ingest Windowed-MTP arXiv:2607.21535 to check whether our MTP (Qwen3.6/3.8 MTP) draft path pays a full-context draft-KV tax at long ctx",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D04-A4": {
      "required_outcome": "Audit whether the gv_fattn verify path applies k_rot/Hadamard query rotation per KV partition (split-KV) rather than once; if so, hoist to a single pre-op",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['VERIFY-QUERY-ROT-HOIST-AUDIT-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-loop.md",
          "task_id": "VERIFY-QUERY-ROT-HOIST-AUDIT-1",
          "task_text": "- [ ] **VERIFY-QUERY-ROT-HOIST-AUDIT-1** [non-inference] Audit v13.1 split-KV flash-attention verify kernels (ggml/src/ggml-cuda/fattn-tile.cuh and kv_rot paths) to determine whether query rotation/Hadamard transforms execute redundantly per KV partition rather than once pre-op, filing a concrete hoist patch estimate if confirmed or closing DROP.",
          "acceptance": "Pinned v13.1 code audit of fattn split-KV verify paths confirms redundant per-partition query rotation (with hoist spec) or closes DROP if already hoisted/not applicable."
        }
      ]
    },
    "D04-A5": {
      "required_outcome": "FP4 E2M1/UE8M0 4-bit KV on MI210",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: FP4 E2M1 KV unsupported on gfx90a CDNA2 and only pays off at concurrency >=32: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D04-A6": {
      "required_outcome": "Adopt acceptance-pinning methodology note: when replaying synthetic-payload traces, pin acceptance from a real-text measurement and report it as pin, not result",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D04-A7": {
      "required_outcome": "Add MOAT wave64 fault patterns (uint32 ballot cast, over-wide __shfl width clamp, warpSize-sized arrays, __HIP_PLATFORM_AMD__ before hip_runtime.h, -ffp-contract=fast cross-expression FMA vs bit-exact tests) to the advisory wave64 static check",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['AKX-MOAT-WAVE64-GUARD-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-MOAT-WAVE64-GUARD-1",
          "task_text": "- [ ] **AKX-MOAT-WAVE64-GUARD-1** [non-inference] Add MOAT wave64 fault-pattern checks (uint32 ballot truncation, over-wide __shfl width clamp, warpSize-sized shared arrays, __HIP_PLATFORM_AMD__ ordering before hip_runtime.h, and -ffp-contract=fast vs bit-exact gates) into AutoKernel static preflight checks plus unit tests, and run a bounded static inspection of magnitudedev/magnitude@61035d0bb25b Seismic AVX-512 lowering against our Zen 5 cost model.",
          "acceptance": "AutoKernel static preflight enforces all 5 MOAT wave64 fault checks with passing unit tests (positive/negative fixtures) + ruff clean, and static Seismic AVX-512 vs Zen 5 model note filed."
        }
      ]
    },
    "D04-A8": {
      "required_outcome": "Install moat-cuda-to-rocm skill via npx / adopt MOAT pipeline",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: unpinned third-party npx MOAT skill violates supply-chain pinning; rules extracted directly: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D05-A1": {
      "required_outcome": "Screen pinned Seismic compiler legality, emitted Vulkan and CPU code for a representative current quant and compare against v13.1 on matched correctness and workload; inspect device capabilities first.",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['AKX-MOAT-WAVE64-GUARD-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-MOAT-WAVE64-GUARD-1",
          "task_text": "- [ ] **AKX-MOAT-WAVE64-GUARD-1** [non-inference] Add MOAT wave64 fault-pattern checks (uint32 ballot truncation, over-wide __shfl width clamp, warpSize-sized shared arrays, __HIP_PLATFORM_AMD__ ordering before hip_runtime.h, and -ffp-contract=fast vs bit-exact gates) into AutoKernel static preflight checks plus unit tests, and run a bounded static inspection of magnitudedev/magnitude@61035d0bb25b Seismic AVX-512 lowering against our Zen 5 cost model.",
          "acceptance": "AutoKernel static preflight enforces all 5 MOAT wave64 fault checks with passing unit tests (positive/negative fixtures) + ruff clean, and static Seismic AVX-512 vs Zen 5 model note filed."
        }
      ]
    },
    "D05-A2": {
      "required_outcome": "Instrument resident KV versus existing slot save/restore across warm multi-turn requests, then scope a HIP graph/scheduler prototype only if host scheduling is material.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D05-A3": {
      "required_outcome": "Prototype disposable Linux userns plus overlayfs candidate forks with memfd for transient payloads; compare worktree and existing isolation on realistic best-of-N tests, cleanup and escape controls.",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['HARNESS-COW-SANDBOX-FORK-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-COW-SANDBOX-FORK-1",
          "task_text": "- [ ] **HARNESS-COW-SANDBOX-FORK-1** [non-inference] Prototype disposable Linux userns + overlayfs candidate forks (with memfd transient payloads) for best-of-N patch testing in epyc-orchestrator, benchmarking fork/teardown latency, cleanup reliability, and escape-containment fixtures against git worktree / bwrap on Zen 5 EPYC.",
          "acceptance": "Disposable userns+overlayfs+memfd candidate fork prototype passes containment/cleanup pytest suite and files latency/reliability comparison vs git worktree / bwrap on Zen 5."
        }
      ]
    },
    "D05-A4": {
      "required_outcome": "Recheck the original thread and release claims against an immutable source and measured matched benchmarks.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D05-A5": {
      "required_outcome": "Retain the mathematical manuscripts as background; no inference change follows from inspected source.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D06-A1": {
      "required_outcome": "Add Unbound's 21%-empty-at-low-effort figure as a corroborating citation in the HARNESS-LOWBIT-TRACE-CENSUS-1 inputs; no new run.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D06-A2": {
      "required_outcome": "Serve or evaluate Unbound weights.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: abliterated community Unbound weights fail supply-chain GGUF / Lexotomy tool-safety posture: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D06-A3": {
      "required_outcome": "Download or evaluate Unbound GGUF.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: Unbound GGUF declined under supply-chain GGUF / Lexotomy supply-chain posture: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D06-A4": {
      "required_outcome": "Optional Colab research base for character/post-training experiments.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D06-A5": {
      "required_outcome": "Port NVFP4/MXFP8 checkpoint to GGUF for MI210/EPYC.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: NVFP4/MXFP8 Inkling-2-Mini-Base weights lack native gfx90a path and Inkling-2-Mini retired Dec 10: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D07-A1": {
      "required_outcome": "Fold Drex Max v2 into the existing M2 monitor with Bison-1 (intake-3174); reopen on same trigger (non-causal full-attn gate / native /v1/systemone).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D07-A2": {
      "required_outcome": "Use calibration (Brier/ECE) as the comparator metric for the MemRL escalation gate; do not adopt Drex as a router.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D07-A3": {
      "required_outcome": "Per-file repo triage with decision model.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: promoter Heatmap scan claims remain quarantined/unverified without precision/recall or public tool: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D07-A4": {
      "required_outcome": "Optional cheap offline screen: add BM25F field weights (aliases/title/answers over body) arm to the REPL raw-log hybrid eval.",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['MEM-BM25F-FIELD-WEIGHT-SCREEN-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-BM25F-FIELD-WEIGHT-SCREEN-1",
          "task_text": "- [ ] **MEM-BM25F-FIELD-WEIGHT-SCREEN-1** [non-inference] Add an offline BM25F field-weighting arm (weighting aliases/title/answers above body) to the existing REPL raw-log FTS5+dense+RRF retrieval eval on frozen held-out queries (GO >=+2% MRR/Recall@5 with zero latency regression, else DROP; no MCP/dream component adoption).",
          "acceptance": "Offline BM25F field-weighted arm runs on frozen held-out REPL raw-log retrieval suite with pytest passing and files GO (>=+2% MRR/Recall@5) or DROP verdict."
        }
      ]
    },
    "D07-A5": {
      "required_outcome": "Whole component adoption (MCP server, LLM dream).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: whole claude-memory-bridge MCP/LLM-dream stack duplicates existing memory program without eval: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D08-A1": {
      "required_outcome": "Build a skill-trigger eval for .claude/skills (start with research-intake): CSV of id,should_trigger,prompt with explicit/implicit/contextual/negative rows, scored from captured session event traces; report false-positive and false-negative trigger rate per skill.",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['EVL-SKILL-TRIGGER-AND-REGRESSION-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVL-SKILL-TRIGGER-AND-REGRESSION-1",
          "task_text": "- [ ] **EVL-SKILL-TRIGGER-AND-REGRESSION-1** [non-inference] Build a skill-trigger eval harness for .claude/skills (starting with research-intake: frozen CSV of explicit/implicit/contextual/negative prompts scored from captured session traces reporting FP/FN rates after verifying headless trace skill visibility) plus a deterministic failure-trace-to-regression-case promotion helper appending failed REPL/skill trace SHAs and checks to a frozen regression CSV.",
          "acceptance": "Skill-trigger CSV + trace scorer (reporting FP/FN for research-intake) and failure-trace-to-regression promotion CLI pass targeted pytest and ruff clean without Codex-specific coupling."
        }
      ]
    },
    "D08-A2": {
      "required_outcome": "Add process/efficiency deterministic checks for skill runs: expected command order, command-count thrash ceiling, token budget from trace, and git-status cleanliness allowlist after the run.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D08-A3": {
      "required_outcome": "Define a failure-trace to regression-case promotion step: any REPL/skill trace flagged failed gets a manual-fix record appended to a fixed regression CSV (id, source trace sha, check).",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['EVL-SKILL-TRIGGER-AND-REGRESSION-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVL-SKILL-TRIGGER-AND-REGRESSION-1",
          "task_text": "- [ ] **EVL-SKILL-TRIGGER-AND-REGRESSION-1** [non-inference] Build a skill-trigger eval harness for .claude/skills (starting with research-intake: frozen CSV of explicit/implicit/contextual/negative prompts scored from captured session traces reporting FP/FN rates after verifying headless trace skill visibility) plus a deterministic failure-trace-to-regression-case promotion helper appending failed REPL/skill trace SHAs and checks to a frozen regression CSV.",
          "acceptance": "Skill-trigger CSV + trace scorer (reporting FP/FN for research-intake) and failure-trace-to-regression promotion CLI pass targeted pytest and ruff clean without Codex-specific coupling."
        }
      ]
    },
    "D08-A4": {
      "required_outcome": "Add judge length/verbosity-bias control (length-matched pair audit) next to EVL14-JUDGE-ORDER-SWAP-AUDIT-1.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D08-A5": {
      "required_outcome": "Re-implement generic eval-driven-development, human-agreement calibration, tool-selection/data-precision evals.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: generic EDD, judge human-agreement calibration, and tool-eval patterns already covered in eval-tower-program: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D08-A6": {
      "required_outcome": "Port the Codex-specific harness (codex exec --json, --output-schema).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: Codex-specific JSON/schema harness non-transferable to Claude Code skill runner: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1A-A1": {
      "required_outcome": "Do not use this page as a baseline; any Magnitude-vs-v13.1 comparison must be self-measured on MI210/EPYC.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1A-A2": {
      "required_outcome": "Decline treating NVFP4 rows as relevant; MI210 has no native FP4/FP8.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: NVFP4 consumer-NVIDIA benchmark rows inapplicable to MI210 CDNA2 (no FP4/FP8): grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1B-A1": {
      "required_outcome": "Cheap screen: wire n_expert_used_il into qwen3moe/qwen35moe builders in an experimental branch and run a hand-set non-uniform top-k GGUF array vs uniform r at equal sum, with and without token alpha, KLD vs baseline.",
      "review_status": "preserved",
      "review_basis": "Bound directly to exact Stage-3 proposed task(s) ['MOE-TOKEN-ALPHA-CPU-SCREEN-1'] with mechanically checkable done-when and minimum-rigor gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "MOE-TOKEN-ALPHA-CPU-SCREEN-1",
          "task_text": "- [ ] **MOE-TOKEN-ALPHA-CPU-SCREEN-1** [inference] Implement env-gated LLAMA_MOE_TOKEN_ALPHA_KTRAIN token-level routing mass rescale (alpha = sum(top-r)/sum(top-k_train), shared expert untouched, guarded OFF for Gemma4/l1+RMSNorm/norm_w=false/DeepSeek-sigmoid) in both build_moe_ffn and qwen4exp-fused.cpp plus wire existing hparams.n_expert_used_il(il) into qwen3moe/qwen35moe/qwen3next, and run a 6-control Zen 5 CPU screen at r in {4,6} (uniform and hand-set non-uniform array) on Qwen4-35B-A3B and Qwen3.8-Flash-Next measuring KLD vs A/A floor, Tool-JSON accuracy, and paired ABBA tg.",
          "acceptance": "Env-gated LLAMA_MOE_TOKEN_ALPHA_KTRAIN patch passes alpha=1 bit-exact unit parity on v13.1 and Zen 5 CPU 6-control receipt files GO (>=1.10x tg, KLD<=0.005, Tool-JSON drop<=2 pp) or DROP on Qwen4-35B-A3B and Q38FN."
        }
      ]
    },
    "W1B-A2": {
      "required_outcome": "Replace LExI's synthetic-Gaussian Frobenius proxy with a KLD/real-activation per-layer sensitivity sweep before the evolutionary/greedy allocator.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1B-A3": {
      "required_outcome": "Treat LExI as the allocation layer and token alpha as the correction layer in one combined arm; test only on Qwen-family renormalizing models, not Gemma4.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1B-A4": {
      "required_outcome": "Adopt LExI throughput numbers as expectations for our hardware.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: H100 batch-16 vLLM throughput numbers do not transfer to bandwidth-bound MI210/EPYC decode: grounded against v13.1@b50185a54 and active handoffs with zero silent drop.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **MOE-TOKEN-ALPHA-CPU-SCREEN-1** [inference] Implement env-gated LLAMA_MOE_TOKEN_ALPHA_KTRAIN token-level routing mass rescale (alpha = sum(top-r)/sum(top-k_train), shared expert untouched, guarded OFF for Gemma4/l1+RMSNorm/norm_w=false/DeepSeek-sigmoid) in both build_moe_ffn and qwen4exp-fused.cpp plus wire existing hparams.n_expert_used_il(il) into qwen3moe/qwen35moe/qwen3next, and run a 6-control Zen 5 CPU screen at r in {4,6} (uniform and hand-set non-uniform array) on Qwen4-35B-A3B and Qwen3.8-Flash-Next measuring KLD vs A/A floor, Tool-JSON accuracy, and paired ABBA tg."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **MOE-TOKEN-ALPHA-MI210-FUSION-SCREEN-1** [inference] Verify HIP topk-moe fusion still fires on MI210 gfx90a at r==k_train (zero regression OFF) and with LLAMA_MOE_TOKEN_ALPHA_KTRAIN ON, and run a bounded B=1/B=4 tg128 and KLD screen across k in {4,6,8,12,16} on Qwen4-35B-A3B-Q4_K_M."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **HIP-TABLE16-IQ4XS-CONVERT-1** [inference] Port upstream PR #34534 packed table16 lookups to v13.1 ggml/src/ggml-cuda/convert.cu (IQ4_NL/IQ4_XS/MXFP4) and getrows.cu (IQ4_NL, preserving unaligned-safe loads and BF16 fallback), verify test-backend-ops bit-exactness, rocprofv3 VGPR/load counts, and paired MI210 ABBA pp512/get_rows (GO >=2% with 0 spills, else DROP)."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **ROPE-1M-PHASE-PRECISION-1** [inference] Build an independent FP64 RoPE phase/rotation oracle at d1M and d2M, port PR #34498 CPU double RoPE phase generation (scalar/MRoPE/AVX512 cache/fused callers without narrowing), and compare native full-rate FP64 vs 72-bit Cody-Waite double-float RoPE on MI210 gfx90a (including fused callers) for 1M/2M KLD, NIAH parity, and kernel latency (<=1% overhead, 0 spills)."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **QSA-BOUNDED-REPOOL-1** [inference] Port PR #34480 bounded indexer re-pool after sequence remove/copy/restore onto v13.1 QSA (preserving idxk cache, stream isolation, and ordering), audit non-QSA row-list FA scratch reservation bytes with quantized/asymmetric KV, and add boundary unit/parity tests for 1/all/empty selected rows, chunk tails, and forced edit/re-pool equivalence."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KPF-FIRSTUSER-CKPT-REPLAY-1** [inference] Replay an np=8 shared-system-prompt two-wave workload on v13.1 server-context.cpp counting cache_n prefix misses (PR #34490 test shape); if misses reproduce, port first-user checkpoint exemption and pre-batch n_tokens_start near_prompt_end check around our KPF-15/kv_reorder junction and verify 5/5 prefix hits with zero regression."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-IQ2-VNNI-CODEGEN-SCREEN-1** [inference] Inspect Linux GCC/Clang disassembly of v13.1 ggml/src/ggml-cpu/arch/x86/quants.c AVX512-VNNI IQ2_XXS/IQ2_XS/IQ1_M microkernels against PR #34472 memory-source broadcasts and hoisted activation addressing, and run a paired Zen 5 pp512 ABBA screen (GO >=3% pp512 with bit-exact PPL, else DROP as MSVC-only)."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-TOPP-PREFILTER-BENCH-1** [inference] Audit served orchestrator/server sampler chains for top_p/min_p without top_k at V=248K (Qwen4) and microbench PR #34538 max-30 logit tail pre-filter + dynamic histogram partial sort against v13.1 (including OPT-83 AVX-512 softmax) on Zen 5 (GO >=0.3 ms/tok saved on served chain, else DROP)."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **DF2-CONFIDENCE-TRUNC-SCREEN-1** [inference] Screen ExLlamaV3 v1.7.3 DraftConfidenceCalibrator-style early draft truncation using existing DFlash2 drafter logit confidence scores against fixed block size on Qwen4-35B-A3B (6-control held-out prompt split; GO >=2% paired tok/s at 0 greedy token divergence, else DROP)."
    },
    {
      "owner": "handoffs/active/autokernel-loop.md",
      "task_text": "- [ ] **VERIFY-QUERY-ROT-HOIST-AUDIT-1** [non-inference] Audit v13.1 split-KV flash-attention verify kernels (ggml/src/ggml-cuda/fattn-tile.cuh and kv_rot paths) to determine whether query rotation/Hadamard transforms execute redundantly per KV partition rather than once pre-op, filing a concrete hoist patch estimate if confirmed or closing DROP."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-MOAT-WAVE64-GUARD-1** [non-inference] Add MOAT wave64 fault-pattern checks (uint32 ballot truncation, over-wide __shfl width clamp, warpSize-sized shared arrays, __HIP_PLATFORM_AMD__ ordering before hip_runtime.h, and -ffp-contract=fast vs bit-exact gates) into AutoKernel static preflight checks plus unit tests, and run a bounded static inspection of magnitudedev/magnitude@61035d0bb25b Seismic AVX-512 lowering against our Zen 5 cost model."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EVL-SKILL-TRIGGER-AND-REGRESSION-1** [non-inference] Build a skill-trigger eval harness for .claude/skills (starting with research-intake: frozen CSV of explicit/implicit/contextual/negative prompts scored from captured session traces reporting FP/FN rates after verifying headless trace skill visibility) plus a deterministic failure-trace-to-regression-case promotion helper appending failed REPL/skill trace SHAs and checks to a frozen regression CSV."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-COW-SANDBOX-FORK-1** [non-inference] Prototype disposable Linux userns + overlayfs candidate forks (with memfd transient payloads) for best-of-N patch testing in epyc-orchestrator, benchmarking fork/teardown latency, cleanup reliability, and escape-containment fixtures against git worktree / bwrap on Zen 5 EPYC."
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEM-BM25F-FIELD-WEIGHT-SCREEN-1** [non-inference] Add an offline BM25F field-weighting arm (weighting aliases/title/answers above body) to the existing REPL raw-log FTS5+dense+RRF retrieval eval on frozen held-out queries (GO >=+2% MRR/Recall@5 with zero latency regression, else DROP; no MCP/dream component adoption)."
    }
  ]
}
```
