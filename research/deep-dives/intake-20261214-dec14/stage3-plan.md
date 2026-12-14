# Research Intake Stage-3 Plan — Dec 14, 2026 Morning Brief

> [!NOTE]
> **Pre-Approval Validation:** `validate_intake.sh --plan-file ... --session-file ...` **PASS (`EXIT=0`)** — `OK: Taxonomy valid, 4037 index entries validated`, `154/154` `dive-verified` raw anchors cryptographically verified (`anchor_mark: found=true`), `format_version: 2`, `0` handoff writes.

- **Lane head:** `c3309ebad7cfed7f69b593cea375864df8c4e29c` (live champion `production-consolidated-v13.1@b50185a54`; E23 AutoPilot Wave 5 active)
- **Coverage:** `27` submitted external sources -> `1` dated re-encounter (`intake-3881` PiedPiperKV, still v1) + `26` brand-new entries (`intake-4008..intake-4033`) + `8` Stage-2b Wave-1 expansions (`intake-4034..intake-4041`: `Liger-DSA`, `DoSA`, `Guess-Verify-Refine`, `TableTune`, `ROCm InferaSim`, `HIGGS`, `Purified OPSD`, `CATS`; Wave 1 converged with `TensorRT-LLM` already in KB).
- **Verification:** `33/34` brand-new entries `dive-verified` with **`154/154` (`100%`)** raw anchors cryptographically verified (`anchor_mark: found=true`); `1` entry (`intake-4016` `gitlab.inria.fr/bramas/treecode-attention`) kept honestly `stage1-unverified` (`PARTIAL`) because `gitlab.inria.fr` served an Anubis Proof-of-Work anti-bot challenge (NOT bypassed; repo inspected via standard `git clone @30e765bf175d`; **zero numbers quoted from `intake-4016`** — all BIRCH-TC metrics anchored under companion `intake-4015` `arXiv:2612.18616v1`).
- **Subagent Fan-Out:** `5x Claude Opus` (`d01`, `d02`, `d03`, `d05`, `w1a`), `5x Claude Sonnet` (`d04`, `d07`, `d08`, `w1b`, `w1c` + `d03`/`d05` finishers), `1x Codex Terra` (`d06`), `4x Claude Haiku` (independent SC76 per-claim second-reader entailment audit across `154/154` pairs).
- **SC76 Second-Reader Audit (`154/154`):** `71` entailed, `83` partial (compound claims whose core number/predicate is supported by the excerpt and adjacent sentences add qualifiers), **`0` swapped indices**, **`0` contradictions** (`not_entailed = 0`).
- **Colab Training (`INF-89`):** `0` new Colab GPU-hours added (`7-16 G4-h` committed of `~200 G4-h`, `0` burned). `AQUA-KV` gated by zero-cost offline `R^2` probe (`AQUAKV-HYBRID-PREDICT-PROBE-1`); `MinCPSD` & `Purified OPSD` kept unqueued/monitor (`M3`); Qwen4 LoRA-GRPO RL stays BLOCKED.

## Key Overturns & Codebase Reality Checks (Why 9 Sources Were Declined Immediately)

| Source | Steering / Headline Claim | Verified Reality Against `v13.1@b50185a54` & Live Stack | Action |
|---|---|---|---|
| `intake-4009` (`llama.cpp#34606`) | Prepared MMVQ for `N=6..28` cols may speed up MI210 `np=4` / DFlash2 block-16 verify | Dispatch gate is strictly `cc == GGML_CUDA_CC_VEGA20` (`gfx906`), NEVER runs on `gfx90a`, and caps rows at `<=128` (`<=512` Q4_K) | **Decline** |
| `intake-4010` (`llm.asm#265`) | Single-doorbell `/dev/kfd` AQL chain vs HIP graph replay overhead | RDNA2 wave32 hand-assembly; our own `rocprofv3` (`kernel-champion-and-promotion.md:376`) puts HIP graph API overhead at **`0.00%` of wall time** | **Decline** |
| `intake-4012` (`llama.cpp#34639`) | AVX-512 VNNI multi-row weight reuse for CPU MoE experts | `IQ2_S`-only in `ggml-cpu/tiled/` (absent in our fork); our production Zen 5 CPU MoE runs `GGML_IQK=1` multi-row kernels already | **Decline** |
| `intake-4026` (`Downshift`) | Nested INT8/INT4 KV runtime primitive | Requires KIVI asymmetric bit-plane layout incompatible with contiguous `q8_0`/`q4_0` FA loads on MI210 & Zen 5; static `np<=4` lacks bursty preemption | **Decline** |
| `intake-4034` (`Liger-DSA`) | SGLang/Triton DSA indexer with RB3 register unpack | CUDA C++ with inline PTX + vendored DeepGEMM `sm90` FP8 decode histogram (cannot run on `gfx90a`), 3-bit keys unpack to padded LDS, and `98.34%` approx recall breaks our `32/32 KLD=0` QSA bar | **Decline** |
| `intake-4023` (`Qwen4 H100`) | `llama.cpp` MTP does not help Qwen4-35B-A3B | Narrowed: upstream `-np 64 --kv-unified` F16 KV `n-max 3` `T=1.0` had `35.3%` acceptance; our MI210 `:8070` gets `+15.7%` at `k=2` | **Narrowed (`P4`)** |
| `intake-4028` (`BudgetSpec`) | Possibly redundant with yesterday's `DF2-CONFIDENCE-TRUNC-SCREEN-1` DROP | Reattributed: solves batch-global graph-bucket `K` thrash (`433 -> 180` reuse) ONLY at batched `np>=4`; does NOT rescue `np=1` truncation | **Defer (`M2`)** |
| `intake-4019/4020` (`AQUA-KV`) | Deployable near-lossless 2-2.5 bit KV compression | Narrowed: no inference kernels (`TBU`), repo stores `uint8` indices (`~4 b/val`), strictly serial per-layer predictor recompute, and Qwen4's 3-GDN-block gap is untested | **Offline probe (`P2`)** |
| `intake-4021/4022` (`SearchEvo` / `Improving the Improver`) | Harness RSI & generation-wise fluctuation | Verified live codebase gaps: `EV-14b` 3-state gate has **`0` hits** in `safety_gate.py`, no `expected_delta` on E23 trials, no generation-wise proposer replay, and no adaptation-vs-sealed-test gap for E23 champions | **4× S3 tasks (`P6`)** |
| `intake-4036` (`Guess-Verify-Refine`, Wave-1) | Step-repeat exact decode top-k (`0.35–0.50` overlap on DeepSeek) | Opus measured our OWN saved QSA `indexer_top_k` traces: **`0.604` overlap at 32K and `0.547` at 130K**; `k_top_k_w34c` is `6.38%`/`9.16%` of decode wall (`256K`/`704K`) | **Screen (`P1`, S1)** |

## Hardware Portability Matrix (MI210 `gfx90a` vs EPYC 9655 Zen 5)

| Family / Entry | Core Performance Principle | MI210 (`gfx90a`, CDNA2, wave64, 64 KB LDS, no FP8) | EPYC 9655 (Zen 5, AVX-512 VNNI, NPS4, 1.13 TB DDR5) |
|---|---|---|---|
| `intake-4036` GVR | Bit-exact guess-verify-refine top-k via consecutive-step repeat + ballot-free collector | **Works (port needed):** no FP8; maps to wave64 `__ballot` + `<=32 KB` LDS cap; `32/32 KLD=0` | **Works:** AVX-512 compare+popcount over L2/L3 score rows |
| `intake-4014` LIGER | Query/head grouping + low-bit prefill scoring + decode histogram | **Partial:** grouping/tiling port to FP16 MFMA (INT8 MFMA == FP16 peak, no INT4/FP8); decode FP8 histogram blocked | **Partial:** `u8 x s8` `vpdpbusd` VNNI suits coarse scan; needs offline recall gate first |
| `intake-4015` BIRCH-TC | Zero-padding CSR SoA + 64-wide tiles + monopole/damped quadrupole far-field | **Partial:** 64-wide tiles fit wave64 MFMA, 5 decode kernels graph-safe; builder/flush has 5 host syncs | **Partial:** numpy reference usable for offline KL/bytes screen; GPU Triton prod path blocked |
| `intake-4008` ExLlamaV3 v1.7.4 | Graph-safe claim/fill/map VRAM hot-block slot ring over pinned host KV | **Partial (>2M trigger):** atomics work on gfx90a; PCIe Gen4 x16 allows ~294 MB/step @ 85 t/s; 1M/2M already resident | **Host store:** 1.13 TB DDR5 ideal authoritative pinned backing tier |
| `intake-4011` PR `#34649` | `needs_batch_threads()` decode-threadpool selection for multi-seq decode | **N/A** (CPU threadpool only) | **Works:** fixes latent `src/llama-context.cpp:2301` bug before split `-t != -tb` NUMA recipes |
| `intake-4030` CASE | Contribution-aware expert ranking (`gate * norm` estimate) | **Partial:** ragged dynamic `k` hurts GPU grouping; test fixed reduced `k` first | **Partial:** B=1 skips DDR5 weight loads if estimator overhead stays <=2% |
| `intake-4017` QiMeng-FPA | Deterministic analytic data-movement / LDS / occupancy / pipeline model | **Partial:** recalibrate to 104 CU, wave64, 64 KiB LDS, 1.6 TB/s HBM2e on archived traces | **Partial:** requires separate DDR5/L2/L3/NPS4 CPU profile |
| `intake-4025` Premix | Geometric `O(log T)` checkpoint retention + coupled checkpoint/KV eviction | **Works (policy):** applies directly to `llama-server` ctx-checkpoints on MI210 slots | **Works (policy):** applies to CPU `np=4` slots |
| `intake-4019` AQUA-KV | Cross-layer linear K/V predictor + Hadamard/HIGGS residual | **Partial:** math maps to MFMA+LDS, but zero HIP kernels exist and serial chain adds step latency | **Partial:** WHT vectorizes on AVX-512, zero ggml kernels; gate via offline R^2 probe first |

## Work packets

| Packet | Action | Owner |
|---|---|---|
| P1 | Bit-exact wave64 GVR QSA top-k (`QSA-GVR-TOPK-1`) + offline CPU screens for FP16 LIGER grouping & BIRCH far-field KV arms | handoffs/active/long-context-program.md |
| P2 | Offline multi-turn replay for Premix geometric checkpoint retention + offline CPU linear R^2 probe for AQUA-KV on Qwen4 10 global layers (`0 G4-h`) | handoffs/active/kv-cache-program.md |
| P3 | Equal-budget CASE contribution-aware arm on Zen 5 CPU MoE + PR `#34649` 6-line `needs_batch_threads()` decode-threadpool guard | handoffs/active/cpu-decode-roofline-program.md |
| P4 | Bounded Zen 5 48T/96T sampled-temperature (`T=0.5–0.7`) Q38FN MTP depth sweep `d in {1,2,3,5}` | handoffs/active/speculative-decoding.md |
| P5 | Offline deterministic `gfx90a` Formal Performance Analyzer calibrated against archived `AKX-ALL-35`/C6 traces (`rho >= 0.85` gate) | handoffs/active/autokernel-akx-program.md |
| P6 | Four concrete `epyc-orchestrator` E23 AutoPilot & EVL14 hardening tasks: wire `EV-14b` + `INVALIDATE`, predeclare `expected_delta`, generation-wise proposer replay + stop rule, E23 adaptation-vs-sealed-test gap | handoffs/active/eval-tower-program.md |
| P7 | Read-only Qwen4 router-logit capture hook + offline shadow replay as supplementary features inside `typed_decisions`/`SkillBank`/hybrid routing | handoffs/active/routing-program.md |
| M1 | Deferred long-context triggers: ExLlamaV3 `v1.7.4` hot-block offload (`>2M` trigger), `DoSA` exact pruning (sparse prefill `>=512K` trigger), `KVCC` 7-op checklist (no code) | handoffs/active/long-context-program.md |
| M2 | Deferred serving/quant monitors: `BudgetSpec` batched `np>=4` graph-bucket `K`, PR `#34584` TP2 P2P mailbox (`DP2 +30.43%`), `HIGGS` DP per-layer bit allocation | handoffs/active/speculative-decoding.md |
| M3 | Colab Training (`INF-89`, `0` new G4-h): `intake-3881` PiedPiperKV re-encounter caveat + unqueued `MinCPSD`/`Purified OPSD` monitors (G1–G6 & Qwen4 RL block unchanged) | handoffs/active/colab-training-program.md |
| K1 | Knowledge-only hazard & provenance notes: `llama-server --kv-unified` HTTP 500 hazard (`intake-4024`) + `treecode-attention` Anubis/kernel caveats (`intake-4016`) | handoffs/active/speculative-decoding.md |

## Proposed Handoff Boxes & Compiled Brief Specs (14 Boxes: 5 `[inference]`, 9 `[non-inference]`)

### `QSA-GVR-TOPK-1` (P1 -> `handoffs/active/long-context-program.md` / Track `qsa-long-context-certification` / Lane `S1`)
- [ ] **QSA-GVR-TOPK-1** [inference] Dump QSA indexer scores alongside indices on Qwen4-35B-A3B at 32K/256K/704K (extending our measured 0.604/0.547 consecutive-step top-k overlap) to verify Guess-Verify-Refine threshold margins and multi-row MTP/DFlash2 batching, then prototype a wave64 ballot-free HIP k_top_k_w34c replacement gated at N>=16K with 32/32 KLD=0 bit-exactness and >=1.4x kernel speedup.
      · done when: Score-dump replay confirms GVR hit rate and multi-row behavior at 32K/256K/704K, and wave64 HIP k_top_k_w34c prototype passes 32/32 KLD=0 bit-exactness with >=1.4x kernel speedup (~3-4.5% decode wall upper bound) or files DROP.
      · gate: none        · inputs: `research/deep-dives/intake-20261214-dec14/w1a.md`
- **Brief `--where`:** `epyc-llama:ggml/src/ggml-cuda/topk-moe.cu`, `epyc-llama:src/llama-qsa-idxk-cache.h`
- **Brief `--approach`:** Record QSA indexer score arrays at 32K/256K/704K to verify exact guess threshold stability under single-row and batched MTP/DFlash2 decode, then port GVR ballot-free wave64 top-k with <=32KB LDS cap for occupancy and certify bit-exactness.
- **Brief `--acceptance`:** QSA indexer score replay and wave64 HIP GVR top-k prototype pass 32/32 KLD=0 bit-exactness on MI210 at 256K/704K with >=1.4x top-k kernel speedup (else DROP).

### `QSA-LIGER-GROUPING-RECALL-SCREEN-1` (P1 -> `handoffs/active/long-context-program.md` / Track `qsa-long-context-certification` / Lane `S2`)
- [ ] **QSA-LIGER-GROUPING-RECALL-SCREEN-1** [non-inference] Run an offline CPU screen (pinned taskset -c 20-23, zero champion contact) on captured Qwen4-35B-A3B 10-layer QSA idxk pooled keys at 256K and 1M measuring top-k recall of FP16 query-group and head-group prefill scoring vs exact baseline (GO >=99.5% recall at >=2x scoring FLOP reduction, else DROP).
      · done when: Offline CPU recall-vs-FLOP receipt on 10 QSA layers at 256K/1M files GO (>=99.5% recall, >=2x FLOP reduction) or DROP.
      · gate: none        · inputs: `research/deep-dives/intake-20261214-dec14/d03.md` `research/deep-dives/intake-20261214-dec14/w1a.md`
- **Brief `--where`:** `epyc-llama:src/llama-qsa-idxk-cache.h`
- **Brief `--approach`:** Evaluate LIGER's query-group and head-group prefill candidate reduction offline in FP16 on dumped Qwen4 QSA idxk tensors without any FP8 assumption, checking recall against our bit-exact top-k set.
- **Brief `--acceptance`:** Offline CPU screen on captured Qwen4 256K/1M QSA idxk tensors reports exact recall and FLOP reduction with GO (>=99.5% recall, >=2x FLOP cut) or DROP.

### `BIRCH-FARFIELD-OFFLINE-ARM-1` (P1 -> `handoffs/active/long-context-program.md` / Track `kv-compaction-offline-screen` / Lane `S2`)
- [ ] **BIRCH-FARFIELD-OFFLINE-ARM-1** [non-inference] Add BIRCH-drop, BIRCH-p0 monopole, and BIRCH-hp damped log(cosh)/tanh quadrupole arms to the existing offline Qwen3.8-27B 32K LOD-OFFLINE-FRONTIER captured-KV harness at matched KV byte budgets (8-12% KV bytes) against AM-beta and hard pruning (GO >=5x KL reduction over matched-byte hard pruning at <=+2% byte overhead, else DROP).
      · done when: Offline Qwen3.8-27B 32K captured-KV frontier receipt compares BIRCH-drop/p0/hp vs AM-beta and hard pruning at matched bytes with GO/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261214-dec14/d03.md`
- **Brief `--where`:** `epyc-root:scripts/research/`
- **Brief `--approach`:** Plug the treecode monopole and damped quadrupole far-field summaries into the existing CPU LOD-OFFLINE-FRONTIER captured-KV harness at matched 8-12% byte budgets and measure attention KL against exact baseline.
- **Brief `--acceptance`:** Offline CPU frontier receipt on captured Qwen3.8-27B 32K KV compares BIRCH-drop/p0/hp against AM-beta and hard pruning with GO (>=5x KL reduction at <=+2% bytes) or DROP.

### `KPF-CKPT-GEOMETRIC-RETENTION-1` (P2 -> `handoffs/active/kv-cache-program.md` / Track `kv-prefix-fork-and-paged-attention` / Lane `S3`)
- [ ] **KPF-CKPT-GEOMETRIC-RETENTION-1** [non-inference] Run an offline replay screen on saved multi-turn agentic prompt traces comparing llama-server ctx-checkpoint LRU (+ KPF-FIRSTUSER) against Premix's geometric O(log T) spacing rule (p - q >= (T - p)/2) and coupled checkpoint+KV-tail eviction at small --ctx-checkpoints (GO >=15% re-prefill token reduction, else DROP).
      · done when: Offline multi-turn trace replay compares LRU+KPF-FIRSTUSER vs Premix geometric retention + coupled eviction and files GO (>=15% re-prefill token cut) or DROP.
      · gate: none        · inputs: `research/deep-dives/intake-20261214-dec14/d02.md`
- **Brief `--where`:** `epyc-llama:tools/server/server-context.cpp`
- **Brief `--approach`:** Simulate llama-server ctx-checkpoint retention on multi-turn agentic traces comparing current LRU+first-user exemption against Premix O(log T) geometric spacing and coupled checkpoint/KV eviction.
- **Brief `--acceptance`:** Offline trace replay logs re-prefill token counts across --ctx-checkpoints budgets and records GO (>=15% re-prefill reduction) or DROP.

### `AQUAKV-HYBRID-PREDICT-PROBE-1` (P2 -> `handoffs/active/kv-cache-program.md` / Track `kv-compaction-offline-screen` / Lane `S3`)
- [ ] **AQUAKV-HYBRID-PREDICT-PROBE-1** [non-inference] Using existing offline photon-capture K/V tensors for Qwen4-35B-A3B's 10 global-attention layers (each separated by 3 GDN+MoE blocks), fit closed-form linear ridge predictors from reconstructed layer l-1 to layer l pre-RoPE K and V to measure cross-layer explained variance R^2 (GO K R^2 >= 0.80 before any Colab or HIP kernel spend, else DROP).
      · done when: Offline CPU linear-predictability probe reports per-layer K and V R^2 on Qwen4-35B-A3B 10 global layers with GO (K R^2 >= 0.80) or DROP (0 G4-h spent).
      · gate: none        · inputs: `research/deep-dives/intake-20261214-dec14/d04.md`
- **Brief `--where`:** `epyc-root:scripts/research/`
- **Brief `--approach`:** Test whether AQUA-KV's linear cross-layer key/value predictability survives the 3-block GDN+MoE gap between Qwen4's 10 KV-bearing layers using closed-form ridge regression on saved photon-capture tensors.
- **Brief `--acceptance`:** Offline CPU probe prints per-layer K and V explained variance R^2 on Qwen4-35B-A3B captured KV and closes GO (K R^2 >= 0.80) or DROP with zero GPU/Colab spend.

### `MOE-CASE-ALPHA-1` (P3 -> `handoffs/active/cpu-decode-roofline-program.md` / Track `moe-routing-tap-and-locality-measurement` / Lane `S2`)
- [ ] **MOE-CASE-ALPHA-1** [inference] Add an equal-budget k in {4, 6} CASE contribution-aware expert ranking arm (combining router weight and activation/down-proj norm estimate, preserving shared expert) alongside gate-only top-k with and without LLAMA_MOE_TOKEN_ALPHA_KTRAIN on Zen 5 CPU Qwen4-35B-A3B and Qwen3.8-Flash-Next, measuring estimator bytes, KLD, Tool-JSON accuracy, and paired ABBA tg (GO >=+2 pp Tool-JSON or <=0.5x KLD vs gate-only at <=2% tg cost, else DROP).
      · done when: Zen 5 CPU screen logs paired gate-only vs CASE ranking (with/without token-alpha) at k in {4, 6} including estimator overhead bytes, KLD, Tool-JSON, and ABBA tg with GO/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261214-dec14/d06.md`
- **Brief `--where`:** `epyc-llama:src/llama-graph.cpp::build_moe_ffn`, `epyc-llama:src/models/qwen4exp-fused.cpp`
- **Brief `--approach`:** Compare CASE contribution-aware ranking against standard gate-only top-k at matched k=4/6 on Zen 5 CPU MoE decode, explicitly charging estimator memory/compute cost against bandwidth saved from skipped experts.
- **Brief `--acceptance`:** Paired Zen 5 ABBA + KLD + Tool-JSON receipt on Qwen4-35B-A3B and Q38FN files GO (>=+2 pp Tool-JSON or <=0.5x KLD vs gate-only at <=2% tg overhead) or DROP.

### `TPOOL-NSEQ-GUARD-1` (P3 -> `handoffs/active/numa-placement-and-contention.md` / Track `numa-threadpool-hygiene` / Lane `S2`)
- [ ] **TPOOL-NSEQ-GUARD-1** [inference] Backport upstream PR #34649's 6-line needs_batch_threads() decode-threadpool selector to v13.1 src/llama-context.cpp:2301 (replacing latent ubatch.n_tokens > 1 bug) and add a unit/launch guard verifying pure multi-sequence decode routes to threadpool (-t) whenever -t != -tb.
      · done when: 6-line needs_batch_threads() patch compiles cleanly on v13.1, passes multi-sequence decode threadpool unit test with -t != -tb, and shows zero regression on -t == -tb launches.
      · gate: none        · inputs: `research/deep-dives/intake-20261214-dec14/d01.md`
- **Brief `--where`:** `epyc-llama:src/llama-context.cpp`
- **Brief `--approach`:** Port PR #34649 needs_batch_threads() predicate onto v13.1 src/llama-context.cpp:2301 so multi-sequence single-token-per-seq ubatches select decode threadpool instead of threadpool_batch, and add unit coverage.
- **Brief `--acceptance`:** Patched v13.1 passes targeted multi-sequence threadpool selection unit test under -t != -tb with zero behavioral change on current -t == -tb production configs.

### `Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1` (P4 -> `handoffs/active/speculative-decoding.md` / Track `mtp-depth-calibration` / Lane `S2`)
- [ ] **Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1** [inference] Run a bounded Zen 5 48T/96T paired ABBA MTP depth sweep d in {1, 2, 3, 5} on Qwen3.8-Flash-Next at sampled temperatures T=0.5-0.7 across chat and code prompts (testing whether the MTP depth-2 knee observed in 2612.17856 and 2612.18125 improves tok/s over our current d=5 default under sampled orchestrator traffic; GO >=3% paired tok/s, else keep d=5).
      · done when: Paired Zen 5 48T/96T ABBA receipt reports per-position acceptance decay and tok/s for d in {1, 2, 3, 5} at T=0.5-0.7 on Q38FN chat+code prompts with GO (>=3% gain) or keep-d=5 verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261214-dec14/d05.md`
- **Brief `--where`:** `epyc-llama:tools/server/server-context.cpp`
- **Brief `--approach`:** Measure sampled-temperature per-step MTP acceptance curve and paired ABBA decode tok/s across draft depths 1, 2, 3, and 5 on Qwen3.8-Flash-Next 48T/96T CPU to check if depth 2-3 beats d=5.
- **Brief `--acceptance`:** Paired Zen 5 ABBA receipt on Q38FN at T=0.5-0.7 logs acceptance curves and tok/s across d={1,2,3,5}, switching default only if >=3% paired speedup.

### `AKX-FPA-GFX90A-1` (P5 -> `handoffs/active/autokernel-akx-program.md` / Track `autokernel-cross-workload-keep-gate` / Lane `S3`)
- [ ] **AKX-FPA-GFX90A-1** [non-inference] Build an offline deterministic gfx90a (CDNA2: 104 CU, wave64, 64 KiB LDS, 1.6 TB/s HBM2e, MFMA rates) Formal Performance Analyzer calibrated on existing AKX-ALL-35 and C6 rocprofv3 kernel traces, validating held-out Spearman rank correlation before any AutoKernel loop integration (GO held-out rho >= 0.85, else DROP; retired AutoKernel loop hold stays active).
      · done when: Offline gfx90a analytic predictor passes unit tests, logs held-out Spearman rank correlation on existing AKX-ALL-35/C6 traces, and files GO (rho >= 0.85) or DROP without touching GPU or retired-loop hold.
      · gate: none        · inputs: `research/deep-dives/intake-20261214-dec14/d06.md`
- **Brief `--where`:** `epyc-root:scripts/autokernel/primitive_contracts.py`
- **Brief `--approach`:** Translate QiMeng-KernelAgent's deterministic data-movement/occupancy/pipeline performance model to CDNA2 gfx90a hardware constants and test fail-closed held-out kernel ranking on archived rocprofv3 traces.
- **Brief `--acceptance`:** Offline gfx90a FPA passes targeted pytest + ruff clean and achieves held-out Spearman rho >= 0.85 on archived AKX-ALL-35/C6 traces (else DROP).

### `EV14-WIRE-INVALIDATE-1` (P6 -> `handoffs/active/eval-tower-program.md` / Track `scoring-infra-standardization` / Lane `S3`)
- [ ] **EV14-WIRE-INVALIDATE-1** [non-inference] Wire the already-built EV-14b 3-state resolution-band gate (PASS/INCONCLUSIVE_BAND/FAIL in ev14_resolution_band_gate.py) into epyc-orchestrator safety_gate.py (currently 0 hits) and add SearchEvo's explicit INVALIDATE verdict for infra_failed or widespread-missingness trials so corrupted runs re-execute instead of counting as Accept or Reject.
      · done when: safety_gate.py enforces EV-14b 3-state + INVALIDATE verdict with positive/negative unit tests covering PASS, INCONCLUSIVE_BAND, FAIL, and INVALIDATE paths, pytest + ruff clean.
      · gate: none        · inputs: `research/deep-dives/intake-20261214-dec14/d07.md`
- **Brief `--where`:** `epyc-orchestrator:scripts/autopilot/safety_gate.py`, `epyc-orchestrator:scripts/autopilot/ev14_resolution_band_gate.py`
- **Brief `--approach`:** Connect existing ev14_resolution_band_gate.py into safety_gate.py and emit a dedicated INVALIDATE status on infrastructure/missingness failures so corrupted eval runs trigger repair+rerun rather than poisoning trial history.
- **Brief `--acceptance`:** safety_gate.py imports and enforces EV-14b + INVALIDATE with targeted pytest passing across all four verdict branches and ruff clean.

### `AP-PREDECLARE-EFFECT-1` (P6 -> `handoffs/active/autopilot-program.md` / Track `autopilot-controller-rigor` / Lane `S3`)
- [ ] **AP-PREDECLARE-EFFECT-1** [non-inference] Add a required pre-run expected_signal and expected_delta schema field to AutoPilot trial records in epyc-orchestrator experiment_journal.py (currently absent) and emit a post-gate realized-vs-expected calibration summary, validated via offline replay on persisted E23 trials.
      · done when: experiment_journal.py schema enforces predeclared expected_signal/expected_delta with backward-compatible read support for legacy trials, plus calibration report and targeted pytest + ruff clean.
      · gate: none        · inputs: `research/deep-dives/intake-20261214-dec14/d07.md`
- **Brief `--where`:** `epyc-orchestrator:scripts/autopilot/experiment_journal.py`
- **Brief `--approach`:** Require each AutoPilot mutation proposal to record its target metric and predicted gain direction before execution, then log realized-vs-expected sign/magnitude calibration after safety_gate evaluation.
- **Brief `--acceptance`:** Updated experiment_journal.py schema passes backward-compatibility and calibration-summary pytest suite on persisted E23 journal fixtures with ruff clean.

### `AP-PROPOSER-GENWISE-EVAL-1` (P6 -> `handoffs/active/autopilot-program.md` / Track `autopilot-controller-rigor` / Lane `S3`)
- [ ] **AP-PROPOSER-GENWISE-EVAL-1** [non-inference] Build an offline replay-only generation-wise proposer/controller evaluation script for E23 AutoPilot scoring every saved proposer era against one fixed reference configuration on a sealed split, emitting the full per-generation series (not first-vs-last) against an A/A noise floor plus a consecutive-regression stop rule.
      · done when: Replay script emits per-generation E23 proposer series vs fixed reference + A/A noise band and enforces a stop-rule trigger on consecutive regressions, with targeted pytest + ruff clean.
      · gate: none        · inputs: `research/deep-dives/intake-20261214-dec14/d07.md`
- **Brief `--where`:** `epyc-orchestrator:scripts/autopilot/experiment_journal.py`
- **Brief `--approach`:** Guard against Improving-the-Improver generation-wise fluctuation by scoring every historical E23 proposer era on a fixed sealed split, plotting full per-generation deltas vs A/A noise, and flagging multi-generation decay.
- **Brief `--acceptance`:** Offline E23 generation-wise replay script runs on saved trial logs, outputs full series + stop-rule verdict, and passes targeted pytest + ruff clean.

### `EV-ADAPT-TEST-GAP-1` (P6 -> `handoffs/active/eval-tower-program.md` / Track `scoring-infra-standardization` / Lane `S3`)
- [ ] **EV-ADAPT-TEST-GAP-1** [non-inference] Extend EVL14's zero-overlap held-out split audit from SkillBank skills to E23 AutoPilot config champions by computing and logging the adaptation-split vs sealed-test-split delta for every accepted champion and flagging non-transferring overfit wins.
      · done when: Audit helper computes adaptation-vs-sealed-test delta for E23 accepted champions, flags negative-transfer champions, and passes targeted pytest + ruff clean.
      · gate: none        · inputs: `research/deep-dives/intake-20261214-dec14/d07.md`
- **Brief `--where`:** `epyc-orchestrator:scripts/autopilot/safety_gate.py`
- **Brief `--approach`:** Close the E23 config-trial transfer blind spot identified by Improving the Improver by pairing adaptation-set gain against sealed held-out split performance for each accepted AutoPilot champion.
- **Brief `--acceptance`:** Adaptation-vs-sealed-test gap reporter runs cleanly over E23 champion checkpoints, flags non-transferring wins, and passes targeted pytest + ruff clean.

### `ROUTE-MOER-SHADOW-1` (P7 -> `handoffs/active/routing-program.md` / Track `decision-engine-and-routing-features` / Lane `S3`)
- [ ] **ROUTE-MOER-SHADOW-1** [inference] Prototype a read-only experimental callback capturing aggregated Qwen4-35B-A3B internal MoE router logits (accounting for exact extraction/transfer/prefill overhead) and run an offline shadow replay on frozen held-out prompts evaluating MoER features as additional evidence inside our existing typed_decisions/SkillBank/hybrid router vs incumbent baselines (reporting abstention/invalid denominator, latency, and held-out quality; zero live routing mutation).
      · done when: Read-only callback extraction cost measured and offline shadow replay compares incumbent hybrid/typed_decisions/SkillBank vs +MoER features across frozen held-out prompts with GO (>=+2 pp held-out routing accuracy at <=2 ms overhead) or DROP.
      · gate: none        · inputs: `research/deep-dives/intake-20261214-dec14/d06.md`
- **Brief `--where`:** `epyc-llama:src/llama-graph.cpp`, `epyc-orchestrator:src/routing_decision.py`
- **Brief `--approach`:** Extract device-aggregated MoE router logits from Qwen4 prefill via an opt-in read-only hook, charge full extraction/transfer cost, and replay offline as supplementary features alongside typed_decisions and SkillBank without altering live routing.
- **Brief `--acceptance`:** Offline shadow replay receipt logs extraction latency, abstention/invalid denominator, and held-out routing accuracy vs incumbent hybrid/typed_decisions/SkillBank baselines with GO/DROP verdict.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| D01-A1 | intake-4009 | Verify whether PR #34606 HIP prepared MMVQ dispatch activates on MI210 gfx90a for np=4 or DFlash2 block-16 verify. | decline: dispatch gate is VEGA20 gfx906 only and row cap <=128 excludes MI210 gfx90a decode and DFlash2 block-16 verify |
| D01-A2 | intake-4010 | Assess llm.asm #265 /dev/kfd single-doorbell AQL packet chain against MI210 HIP graph replay overhead. | decline: hand-written RDNA2 wave32 assembly does not port to gfx90a and live rocprofv3 shows 0.00% HIP graph API wall time |
| D01-A3 | intake-4011 | Backport PR #34649 6-line needs_batch_threads() decode-threadpool fix at src/llama-context.cpp:2301 with launch guard before any -t != -tb NUMA recipe. | P3 / TPOOL-NSEQ-GUARD-1 |
| D01-A4 | intake-4012 | Assess PR #34639 CPU AVX-512 VNNI IQ2_S multi-row expert weight reuse for Zen 5 IQ4_XS/Q4_K MoE paths. | decline: IQ2_S only in absent ggml-cpu/tiled subsystem while production Zen 5 CPU MoE already uses multi-row GGML_IQK kernels |
| D01-A5 | intake-4013 | Monitor PR #34584 HIP P2P mailbox/peer-pull AllReduce (and prereq #34574) for dual-MI210 tensor parallelism. | M2 |
| D02-A1 | intake-4008 | Retain ExLlamaV3 v1.7.4 qsa_hot.py claim/fill/map + epoch-stamped VRAM slot ring as deferred reference design for >2M QSA host offload. | M1 |
| D02-A2 | intake-4025 | Offline multi-turn agentic replay comparing llama-server ctx-checkpoint LRU (+KPF-FIRSTUSER) vs Premix geometric O(log T) spacing and coupled checkpoint+KV eviction. | P2 / KPF-CKPT-GEOMETRIC-RETENTION-1 |
| D02-A3 | intake-4026 | Assess Downshift nested INT8/INT4 bit-plane KV runtime primitive for llama.cpp q8_0/q4_0 KV. | decline: bit-plane KIVI asymmetric layout breaks contiguous q8_0/q4_0 FA loads on MI210 and Zen 5 and static np<=4 lacks bursty preemption |
| D03-A1 | intake-4014 | Offline CPU recall-vs-FLOP screen of FP16 query-group/head-group prefill scoring on captured Qwen4 10-layer QSA idxk tensors at 256K/1M. | P1 / QSA-LIGER-GROUPING-RECALL-SCREEN-1 |
| D03-A2 | intake-4015 | Add BIRCH-drop, BIRCH-p0 monopole, and BIRCH-hp damped quadrupole offline arms into Qwen3.8-27B 32K LOD-OFFLINE-FRONTIER captured-KV harness at matched 8-12% bytes. | P1 / BIRCH-FARFIELD-OFFLINE-ARM-1 |
| D03-A3 | intake-4016 | Record treecode-attention code inspection caveats (Anubis PoW HTTP gate not bypassed; damped log(cosh)/tanh kernel; host syncs in builder/flush) alongside intake-4015. | K1 |
| D03-A4 | intake-4018 | Retain KVCC 7 state-op inventory (load/store/read_manifest/commit_manifest/record/read/match) as a KV-mutation review checklist; reopen only if code ships. | M1 |
| D04-A1 | intake-4019 | Offline CPU closed-form linear predictability probe (R^2) on saved Qwen4-35B-A3B 10 global-layer photon-capture K/V tensors across 3-GDN-block gaps (0 G4-h). | P2 / AQUAKV-HYBRID-PREDICT-PROBE-1 |
| D04-A2 | intake-4020 | Verify AQUA-KV repo kernel status (no inference kernels, uint8 4-bit storage, CUDA-only WHT/FLUTE) gating AQUAKV-HYBRID-PREDICT-PROBE-1 before any port. | P2 / AQUAKV-HYBRID-PREDICT-PROBE-1 |
| D04-A3 | intake-3881 | Record 2026-12-14 PiedPiperKV re-encounter (still v1; poster 131GB->3GB omits 1.6-2.3x slower decode and 268 MB maps) with zero change to COLAB-PHOTON-KV-COMPRESSOR-27B-1. | M3 |
| D05-A1 | intake-4023 | Sampled-temperature (T=0.5-0.7) Zen 5 48T/96T paired ABBA MTP depth sweep d in {1,2,3,5} on Qwen3.8-Flash-Next verifying the depth-2 knee. | P4 / Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1 |
| D05-A2 | intake-4024 | Record upstream llama-server --kv-unified KV-overflow HTTP 500 admission hazard from qwen4-h100-serving raw logs (--no-kv-unified stays mandatory). | K1 |
| D05-A3 | intake-4027 | Evaluate PivotDraft FP8-proxy speculative preview for MI210 gfx90a and EPYC 9655. | decline: requires native FP8 proxy unavailable on gfx90a plus second weight copy and GDN state forking for only 9.3-13.9% vs tuned trees |
| D05-A4 | intake-4028 | Defer BudgetSpec graph-bucket-aware batch-global K controller (solves HIP-graph thrash only at batched np>=4) until speculative serving activates at np>=4. | M2 |
| D05-A5 | intake-4029 | Pair MTP acceptance-curve decay audit with Q38FN sampled-temperature depth sweep (confirms MI210 Qwen4 k=2 knee). | P4 / Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1 |
| D06-A1 | intake-4017 | Build and calibrate an offline deterministic gfx90a Formal Performance Analyzer against archived AKX-ALL-35/C6 rocprofv3 traces (held-out rho >= 0.85 gate). | P5 / AKX-FPA-GFX90A-1 |
| D06-A2 | intake-4030 | Add equal-budget k in {4,6} CASE contribution-aware ranking arm alongside gate-only top-k (with/without token-alpha) in Zen 5 CPU MoE screen. | P3 / MOE-CASE-ALPHA-1 |
| D06-A3 | intake-4031 | Prototype read-only Qwen4-35B-A3B router-logit capture hook and offline held-out shadow replay as supplementary features inside typed_decisions/SkillBank/hybrid routing. | P7 / ROUTE-MOER-SHADOW-1 |
| D07-A1 | intake-4021 | Wire existing EV-14b 3-state resolution-band gate into safety_gate.py and add SearchEvo explicit INVALIDATE verdict for infra/missingness failures. | P6 / EV14-WIRE-INVALIDATE-1 |
| D07-A2 | intake-4021 | Add required pre-run expected_signal/expected_delta fields to AutoPilot experiment_journal.py trial records with post-gate realized-vs-expected calibration. | P6 / AP-PREDECLARE-EFFECT-1 |
| D07-A3 | intake-4022 | Build offline generation-wise E23 proposer/controller evaluation script against fixed reference + A/A noise band with consecutive-regression stop rule. | P6 / AP-PROPOSER-GENWISE-EVAL-1 |
| D07-A4 | intake-4022 | Extend EVL14 zero-overlap held-out split audit from skills to E23 config champions reporting adaptation-vs-sealed-test delta. | P6 / EV-ADAPT-TEST-GAP-1 |
| D08-A1 | intake-4032 | Keep MinCPSD unqueued/monitor in colab-training-program (0 G4-h; single-seed n=41, forgetting 109->98; retain placebo-context logit delta as optional G1/G4 diagnostic). | M3 |
| D08-A2 | intake-4033 | Keep jimmylihui/MinCPSD repo unqueued/monitor (NVIDIA-only launchers, external OpenRouter black-box teacher). | M3 |
| W1A-A1 | intake-4034 | Assess cloned sjyouuuuug/Liger-DSA kernels for gfx90a QSA indexer. | decline: NVIDIA inline PTX and sm90 FP8 DeepGEMM decode histogram cannot run on gfx90a and 98.34% recall violates bit-exact QSA bar |
| W1A-A2 | intake-4035 | Defer DoSA certified exact top-k pruning until sparse QSA/DSA prefill replaces dense QK^T+mask at >=512K. | M1 |
| W1A-A3 | intake-4036 | Dump QSA indexer scores at 32K/256K/704K (building on measured 0.604/0.547 overlap) and prototype bit-exact wave64 HIP GVR k_top_k_w34c replacement. | P1 / QSA-GVR-TOPK-1 |
| W1B-A1 | intake-4037 | Assess TableTune measured per-batch draft-length tables against existing empirical MI210 np rules. | decline: empirical MI210 np on/off draft rules already held in speculative-decoding and finer per-np replay dropped below +5% gate |
| W1B-A2 | intake-4038 | Assess ROCm InferaSim for MI210 gfx90a serving simulation. | decline: MI355X only with zero MI210 coverage, unreleased code, and restrictive non-commercial license |
| W1C-A1 | intake-4039 | Defer HIGGS Hadamard+Gaussian-lattice format (no ROCm/CPU FLUTE kernel); retain DP per-layer sensitivity allocation as --tensor-type reference. | M2 |
| W1C-A2 | intake-4040 | Keep Purified OPSD unqueued/monitor in colab-training-program (0 G4-h; keeps privileged reference context conflicting with G1; revisit only if pilot un-held). | M3 |
| W1C-A3 | intake-4041 | Assess CATS activation thresholding sparsity for MI210/EPYC MoE inference. | decline: dense-model 50% activation sparsity on CUDA Triton is superseded by CASE and breaks contiguous quantized MoE block loads |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-3881",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 records 2026-12-14 re-encounter (still v1; poster 131GB->3GB omits 1.6-2.3x slower decode & 268 MB maps); existing COLAB-PHOTON-KV-COMPRESSOR-27B-1 arm unchanged."
      ]
    },
    {
      "id": "intake-4008",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 retains ExLlamaV3 v1.7.4 qsa_hot.py claim/fill/map + epoch ring as deferred reference design for >2M QSA offload (1M=48.11 GiB, 2M=62.19 GiB fit resident)."
      ]
    },
    {
      "id": "intake-4009",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: PR #34606 dispatch gate is cc == GGML_CUDA_CC_VEGA20 (gfx906) only and <=128-row cap excludes MI210 gfx90a decode and DFlash2 block-16 verify."
      ]
    },
    {
      "id": "intake-4010",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: llm.asm #265 is RDNA2 wave32 hand-assembly and live rocprofv3 shows HIP graph API call overhead is 0.00% of wall time on MI210."
      ]
    },
    {
      "id": "intake-4011",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/numa-placement-and-contention.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / TPOOL-NSEQ-GUARD-1 backports 6-line needs_batch_threads() fix to v13.1 src/llama-context.cpp:2301 with -t != -tb unit guard."
      ]
    },
    {
      "id": "intake-4012",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: PR #34639 is IQ2_S-only in absent ggml-cpu/tiled subsystem; production Zen 5 CPU MoE already uses multi-row GGML_IQK kernels."
      ]
    },
    {
      "id": "intake-4013",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 defers PR #34584 HIP P2P mailbox AllReduce: DP2 already beats -sm tensor by +30.43% on 2xMI210, prereq #34574 unmerged, reviewer hang warning open."
      ]
    },
    {
      "id": "intake-4014",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QSA-LIGER-GROUPING-RECALL-SCREEN-1 screens FP16 query/head grouping recall offline on captured Qwen4 256K/1M QSA idxk tensors."
      ]
    },
    {
      "id": "intake-4015",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / BIRCH-FARFIELD-OFFLINE-ARM-1 adds BIRCH-drop/p0/hp offline arms into Qwen3.8-27B 32K LOD-OFFLINE-FRONTIER harness at matched 8-12% bytes."
      ]
    },
    {
      "id": "intake-4016",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 records treecode-attention code inspection caveats (Anubis PoW HTTP gate not bypassed; damped log(cosh)/tanh kernel; host syncs in builder/flush); stage1-unverified."
      ]
    },
    {
      "id": "intake-4017",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / AKX-FPA-GFX90A-1 builds and calibrates an offline deterministic gfx90a Formal Performance Analyzer against archived AKX-ALL-35/C6 traces."
      ]
    },
    {
      "id": "intake-4018",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 retains KVCC 7 state ops as a KV-mutation review checklist; no public repository exists."
      ]
    },
    {
      "id": "intake-4019",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / AQUAKV-HYBRID-PREDICT-PROBE-1 runs an offline CPU linear predictability R^2 screen on Qwen4 10 global layers (0 G4-h)."
      ]
    },
    {
      "id": "intake-4020",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / AQUAKV-HYBRID-PREDICT-PROBE-1 gates any future kernel/Colab work after repo audit confirmed no inference kernels and uint8 4-bit index storage."
      ]
    },
    {
      "id": "intake-4021",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md",
        "handoffs/active/autopilot-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / EV14-WIRE-INVALIDATE-1 wires EV-14b + INVALIDATE into safety_gate.py and AP-PREDECLARE-EFFECT-1 adds predeclared expected-effect fields to experiment_journal.py."
      ]
    },
    {
      "id": "intake-4022",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autopilot-program.md",
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / AP-PROPOSER-GENWISE-EVAL-1 adds E23 generation-wise proposer replay + stop rule and EV-ADAPT-TEST-GAP-1 reports adaptation-vs-sealed-test delta for accepted champions."
      ]
    },
    {
      "id": "intake-4023",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1 rechecks Q38FN CPU MTP depth d in {1,2,3,5} under sampled T=0.5-0.7; narrows H100 llama.cpp MTP claim to 35.3%-acceptance config."
      ]
    },
    {
      "id": "intake-4024",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 records upstream llama-server --kv-unified KV-overflow HTTP 500 admission hazard (--no-kv-unified stays mandatory); placeholder LICENSE, no adoptable code."
      ]
    },
    {
      "id": "intake-4025",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / KPF-CKPT-GEOMETRIC-RETENTION-1 replays Premix O(log T) geometric spacing + coupled checkpoint/KV eviction on saved multi-turn agentic traces."
      ]
    },
    {
      "id": "intake-4026",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: Downshift bit-plane KIVI asymmetric layout breaks contiguous q8_0/q4_0 FA loads on MI210 and Zen 5 and static np<=4 lacks bursty preemption."
      ]
    },
    {
      "id": "intake-4027",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: PivotDraft requires native FP8 proxy unavailable on gfx90a plus second weight copy and GDN state forking for only 9.3-13.9% vs tuned trees."
      ]
    },
    {
      "id": "intake-4028",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 defers BudgetSpec graph-bucket-aware batch-global K until speculative serving activates at batched np>=4 (does not rescue np=1 truncation DROP)."
      ]
    },
    {
      "id": "intake-4029",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1 tests whether sampled-T acceptance decay favors d=2-3 over d=5 on Q38FN CPU."
      ]
    },
    {
      "id": "intake-4030",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / MOE-CASE-ALPHA-1 adds equal-budget k in {4,6} CASE ranking arm alongside gate-only top-k (with/without token-alpha) on Zen 5 CPU."
      ]
    },
    {
      "id": "intake-4031",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / ROUTE-MOER-SHADOW-1 prototypes read-only router-logit capture and offline held-out shadow replay alongside typed_decisions/SkillBank/hybrid routing."
      ]
    },
    {
      "id": "intake-4032",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 keeps MinCPSD unqueued/monitor (0 G4-h; single-seed n=41, forgetting 109->98; retains placebo-context logit delta as optional G1/G4 probe)."
      ]
    },
    {
      "id": "intake-4033",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 keeps MinCPSD repo unqueued/monitor (NVIDIA-only launchers, external OpenRouter black-box teacher)."
      ]
    },
    {
      "id": "intake-4034",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: Liger-DSA uses NVIDIA inline PTX and sm90 FP8 DeepGEMM decode histogram unusable on gfx90a and 98.34% recall violates bit-exact QSA bar."
      ]
    },
    {
      "id": "intake-4035",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 defers DoSA exact certified top-k pruning until sparse QSA/DSA prefill replaces dense QK^T+mask at >=512K."
      ]
    },
    {
      "id": "intake-4036",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QSA-GVR-TOPK-1 builds on measured 0.604/0.547 consecutive-step QSA overlap to dump scores and prototype bit-exact wave64 HIP k_top_k_w34c replacement."
      ]
    },
    {
      "id": "intake-4037",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: TableTune per-load draft tables are already covered by empirical MI210 np on/off rules and finer per-np replay dropped below +5% gate."
      ]
    },
    {
      "id": "intake-4038",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: ROCm InferaSim models MI355X only with zero MI210 coverage, unreleased artifacts, and CC BY-NC-ND license."
      ]
    },
    {
      "id": "intake-4039",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 defers HIGGS format (no ROCm/CPU FLUTE kernel); retains DP per-layer bit allocation as --tensor-type reference."
      ]
    },
    {
      "id": "intake-4040",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 keeps Purified OPSD unqueued/monitor (0 G4-h; retains privileged reference context conflicting with G1; held CDOPD pilot unchanged)."
      ]
    },
    {
      "id": "intake-4041",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: CATS dense-model 50% activation sparsity on CUDA Triton is superseded by CASE and breaks contiguous quantized MoE block loads."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Cut MI210 QSA decode top-k wall time bit-exactly (32/32 KLD=0) and screen offline sparse-attention prefill grouping and treecode far-field KV summaries on captured Qwen4/Qwen3.8 tensors.",
      "implementation_ref": "llama.cpp@b50185a54 ggml/src/ggml-cuda/topk-moe.cu, src/llama-qsa-idxk-cache.h; saved 32K/130K qsa_topk_traces_20261212 & LOD-OFFLINE-FRONTIER harness",
      "gap": "k_top_k_w34c takes 6.38% (256K) to 9.16% (704K) of MI210 decode time despite measured 0.604/0.547 consecutive-step index repeat; QSA prefill grouping and BIRCH far-field summaries are untested on our captured Qwen KV.",
      "operational_change": "Dump QSA scores and prototype wave64 ballot-free GVR top-k (QSA-GVR-TOPK-1), plus run offline CPU screens for FP16 LIGER prefill grouping (QSA-LIGER-GROUPING-RECALL-SCREEN-1) and BIRCH-drop/p0/hp arms (BIRCH-FARFIELD-OFFLINE-ARM-1).",
      "benefit_direction": "Up to ~3-4.5% bit-exact MI210 decode speedup at 256K-704K and grounded offline GO/DROP gates before any sparse prefill or treecode kernel spend.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "S1 MI210 for GVR prototype (32/32 KLD=0 required); S2/S3 offline CPU pinned taskset -c 20-23 for LIGER and BIRCH screens.",
      "closure_basis": "Three high-leverage sparse-attention screens retained; approximate NVIDIA-only Liger-DSA declined and DoSA exact prefill pruning deferred under M1."
    },
    "P2": {
      "project_objective": "Reduce multi-turn agentic re-prefill tokens via geometric checkpoint spacing and test whether cross-layer KV predictability survives Qwen4's 3-GDN-block hybrid interleaving before any Colab or kernel spend.",
      "implementation_ref": "llama.cpp@b50185a54 tools/server/server-context.cpp (ctx-checkpoints + KPF-FIRSTUSER); saved photon-capture Qwen4-35B-A3B K/V tensors",
      "gap": "llama-server uses LRU ctx-checkpoint eviction without Premix's O(log T) spacing or coupled checkpoint+KV eviction; AQUA-KV cross-layer linearity has never been measured across Qwen4's 3-GDN-block gap.",
      "operational_change": "Run offline multi-turn trace replay for Premix geometric retention + coupled eviction (KPF-CKPT-GEOMETRIC-RETENTION-1) and offline CPU linear ridge R^2 probe on saved Qwen4 KV (AQUAKV-HYBRID-PREDICT-PROBE-1).",
      "benefit_direction": "Lower multi-turn re-prefill cost under tight checkpoint budgets and a zero-Colab-cost GO/DROP gate for cross-layer KV prediction.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Pure offline CPU replay/probes on S3 (0 GPU, 0 Colab G4-h).",
      "closure_basis": "Both zero-hardware-risk offline screens retained; incompatible Downshift bit-plane KV declined and unreleased KVCC deferred under M1."
    },
    "P3": {
      "project_objective": "Test whether contribution-aware expert ranking improves Zen 5 CPU MoE quality under k-reduction and eliminate the latent multi-sequence decode threadpool bug before split -t/-tb NUMA recipes launch.",
      "implementation_ref": "llama.cpp@b50185a54 src/llama-graph.cpp::build_moe_ffn, src/models/qwen4exp-fused.cpp, src/llama-context.cpp:2301",
      "gap": "Current CPU k-reduction screens rank experts by gate weight alone; src/llama-context.cpp:2301 still routes multi-sequence single-token ubatches to threadpool_batch via ubatch.n_tokens > 1.",
      "operational_change": "Add equal-budget CASE ranking arm alongside gate-only + token-alpha on Zen 5 CPU (MOE-CASE-ALPHA-1) and backport PR #34649 6-line needs_batch_threads() with unit guard (TPOOL-NSEQ-GUARD-1).",
      "benefit_direction": "Better Tool-JSON/KLD retention at k in {4,6} if CASE beats gate-only after estimator cost, and guaranteed correct decode threadpool routing under future split -t != -tb NUMA launches.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "S2 Zen 5 CPU Nodes 2+3; isolated experimental branch off v13.1@b50185a54.",
      "closure_basis": "Two bounded CPU tasks retained; IQ2_S-only #34639 and dense-only CATS declined."
    },
    "P4": {
      "project_objective": "Verify whether sampled-temperature orchestrator traffic favors MTP depth d=2-3 over d=5 on Qwen3.8-Flash-Next Zen 5 CPU decode.",
      "implementation_ref": "llama.cpp@b50185a54 tools/server/server-context.cpp; handoffs/active/speculative-decoding.md Q38FN MTP d=5 default",
      "gap": "Both 2612.17856 and 2612.18125 show MTP acceptance knees at depth 2 under non-greedy sampling (matching our MI210 Qwen4 k=2 optimum), whereas Q38FN CPU currently runs d=5 from greedy-heavy sweeps.",
      "operational_change": "Run bounded Zen 5 48T/96T paired ABBA depth sweep d in {1,2,3,5} at T=0.5-0.7 across chat and code prompts (Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1).",
      "benefit_direction": "Higher sampled-traffic decode tok/s on Q38FN CPU if shorter draft depth trims wasted verify bandwidth (>=3% GO threshold).",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "S2 Zen 5 CPU Nodes 2+3; default changes only if >=3% paired speedup.",
      "closure_basis": "Single bounded CPU depth sweep retained; PivotDraft, TableTune, and MI355X-only InferaSim declined; BudgetSpec deferred under M2; llama-server --kv-unified hazard filed under K1."
    },
    "P5": {
      "project_objective": "Replace trial-and-error rocprofv3 kernel sweeps with a calibrated deterministic CDNA2 gfx90a Formal Performance Analyzer before any future AutoKernel loop activation.",
      "implementation_ref": "epyc-root scripts/autokernel/primitive_contracts.py; archived AKX-ALL-35 & C6 rocprofv3 traces",
      "gap": "AutoKernel lacks a deterministic gfx90a data-movement/occupancy/pipeline predictor calibrated against archived traces.",
      "operational_change": "Implement and validate an offline gfx90a Formal Performance Analyzer against archived AKX-ALL-35/C6 traces (AKX-FPA-GFX90A-1).",
      "benefit_direction": "Fail-closed analytic pre-ranking of kernel plans (rho >= 0.85 gate) at zero GPU cost before any future loop edits.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Offline S3 CPU only; retired AutoKernel loop hold remains strictly intact.",
      "closure_basis": "Single offline calibration screen retained."
    },
    "P6": {
      "project_objective": "Close concrete self-evolution and evaluation-gate gaps in live E23 AutoPilot exposed by SearchEvo and Improving the Improver.",
      "implementation_ref": "epyc-orchestrator scripts/autopilot/safety_gate.py, ev14_resolution_band_gate.py, experiment_journal.py:769",
      "gap": "EV-14b 3-state gate is built but has 0 hits in safety_gate.py; trials lack predeclared expected_signal/expected_delta; E23 lacks generation-wise proposer replay, consecutive-regression stop rule, and adaptation-vs-sealed-test gap reporting for config champions.",
      "operational_change": "Wire EV-14b + INVALIDATE into safety_gate.py (EV14-WIRE-INVALIDATE-1), add predeclared expected-effect fields (AP-PREDECLARE-EFFECT-1), add E23 generation-wise proposer replay + stop rule (AP-PROPOSER-GENWISE-EVAL-1), and add E23 adaptation-vs-sealed-test gap audit (EV-ADAPT-TEST-GAP-1).",
      "benefit_direction": "Prevents corrupted infra runs from poisoning AutoPilot stats and catches proposer drift or adaptation-set overfitting before champion promotion.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "S3 offline code + pytest/replay on persisted E23 logs; zero disruption to live E23 Wave 5.",
      "closure_basis": "Four concrete, low-cost S3 hardening tasks retained directly from verified codebase gaps."
    },
    "P7": {
      "project_objective": "Test whether aggregated Qwen4 internal MoE router logits add measurable held-out routing accuracy inside our existing Decision Engine without harming latency or live traffic.",
      "implementation_ref": "llama.cpp@b50185a54 src/llama-graph.cpp; epyc-orchestrator src/routing_decision.py (typed_decisions + SkillBank + hybrid router)",
      "gap": "llama-server does not currently expose aggregated MoE router logits and their extraction/transfer cost vs marginal routing accuracy over typed_decisions/SkillBank is unmeasured.",
      "operational_change": "Prototype a read-only router-logit capture callback and run offline held-out shadow replay against incumbent routing baselines (ROUTE-MOER-SHADOW-1).",
      "benefit_direction": "Potential low-cost domain/difficulty signal if marginal held-out accuracy clears >=+2 pp at <=2 ms total overhead.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Offline shadow replay only; zero live routing mutation.",
      "closure_basis": "Single bounded shadow-replay screen retained."
    },
    "M1": {
      "project_objective": "Track >2M QSA host-offload architecture, exact sparse-prefill pruning, and KV-mutation state-op checklists until prerequisite triggers fire.",
      "implementation_ref": "handoffs/active/long-context-program.md (1M=48.11 GiB, 2M=62.19 GiB resident on MI210); handoffs/active/kv-cache-program.md",
      "gap": "Current 1M-2M QSA fits resident on one MI210; QSA prefill is still dense QK^T+mask; KVCC has no public code.",
      "operational_change": "Monitor ExLlamaV3 v1.7.4 qsa_hot.py design (>2M trigger), DoSA exact pruning (sparse prefill >=512K trigger), and KVCC 7-op review checklist (code release trigger).",
      "benefit_direction": "Preserves vetted designs without premature implementation churn.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Monitor only; reopen only when explicit architectural triggers fire.",
      "closure_basis": "Three deferred monitors logged cleanly with explicit reopen triggers."
    },
    "M2": {
      "project_objective": "Track batched speculative graph-bucketing, dual-MI210 TP2 P2P AllReduce, and DP per-layer bit allocation until workload or upstream prerequisites clear.",
      "implementation_ref": "handoffs/active/speculative-decoding.md (np>=4 MTP / np>=6 DF2 OFF); handoffs/active/kernel-champion-and-promotion.md (DP2 +30.43% vs TP2); handoffs/active/quantization-and-low-bit.md",
      "gap": "Batched np>=4 speculative serving is currently OFF; dual-MI210 DP2 beats TP2 by +30.43% and PR #34584 prereq #34574 is unmerged with an open hang warning; HIGGS lacks ROCm/CPU FLUTE kernels.",
      "operational_change": "Monitor BudgetSpec (reopen if batched np>=4 spec-dec activates), PR #34584 (reopen only if TP2 becomes necessary and #34574 + hang fix merge), and HIGGS DP allocation methodology.",
      "benefit_direction": "Avoids negative-ROI implementation while preserving exact triggers.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Monitor only; zero active GPU/CPU spend.",
      "closure_basis": "Three deferred monitors recorded with concrete reopen triggers."
    },
    "M3": {
      "project_objective": "Keep Colab training queue strictly within existing 7-16 G4-h commitment (0 new G4-h) while recording PiedPiperKV re-encounter and OPSD placebo/purification diagnostics.",
      "implementation_ref": "handoffs/active/colab-training-program.md (COLAB-PHOTON-KV-COMPRESSOR-27B-1, held COLAB-DISTILL-DWC-CDOPD-PILOT-1, G1-G6 gates, Qwen4 LoRA-GRPO RL BLOCKED)",
      "gap": "PiedPiperKV is unchanged at v1; MinCPSD (single-seed n=41, forgetting 109->98) and Purified OPSD (retains privileged context conflicting with G1) do not justify un-holding the CDOPD pilot or spending G4-h.",
      "operational_change": "Record intake-3881 re-encounter caveat and monitor MinCPSD/Purified OPSD at 0 G4-h, keeping placebo-context logit delta as an optional G1/G4 diagnostic probe if the pilot ever un-holds.",
      "benefit_direction": "Protects Colab G4-h budget and G1-G6 hallucination/ASR discipline.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Zero new Colab GPU-hours; Qwen4 LoRA-GRPO RL stays BLOCKED.",
      "closure_basis": "Colab queue untouched; all four distillation/re-encounter items closed cleanly as unqueued monitors."
    },
    "K1": {
      "project_objective": "Preserve operational server hazards and unverified-repo provenance caveats in active handoffs without spawning code tasks.",
      "implementation_ref": "handoffs/active/speculative-decoding.md (:8070 --no-kv-unified); research/deep-dives/intake-20261214-dec14/d03.md & d05.md",
      "gap": "qwen4-h100-serving logs confirm upstream llama-server --kv-unified triggers HTTP 500 under KV pressure; treecode-attention HTTP README is Anubis-gated (repo inspected via git clone).",
      "operational_change": "Log the --kv-unified admission hazard and treecode-attention kernel/provenance caveats as knowledge-only records.",
      "benefit_direction": "Prevents regression to --kv-unified and enforces strict provenance hygiene.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Knowledge-only documentation notes; zero runtime code changes.",
      "closure_basis": "Both provenance/hazard records preserved cleanly."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "S01",
      "source_ref": "intake-4036 (2604.22312v1) + intake-4014 (2612.17562v1) + intake-4015 (2612.18616v1)",
      "implementation_ref": "llama.cpp@b50185a54 topk-moe.cu, llama-qsa-idxk-cache.h; qsa_topk_traces_20261212 & LOD-OFFLINE-FRONTIER",
      "mechanism": "Exact step-repeat GVR top-k + FP16 prefill query/head grouping + BIRCH far-field monopole/quadrupole KV summaries",
      "consumer": "MI210 256K-1M QSA decode/prefill and Qwen3.8-27B KV compaction frontier",
      "application": "Wave64 bit-exact GVR top-k prototype plus two offline CPU screens (LIGER grouping recall, BIRCH far-field arms)",
      "disposition": "actionable",
      "ledger_ids": [
        "W1A-A3",
        "D03-A1",
        "D03-A2"
      ],
      "basis": "Measured 0.604/0.547 QSA consecutive-step overlap on saved traces beats DeepSeek 0.35-0.50; k_top_k_w34c is 6.38-9.16% of decode wall."
    },
    {
      "scan_id": "S02",
      "source_ref": "intake-4034 (Liger-DSA) + intake-4035 (DoSA) + intake-4016 (treecode-attention)",
      "implementation_ref": "llama.cpp@b50185a54 deepseek32.cpp:223-356 dense QK^T+mask; gitlab.inria.fr Anubis gate",
      "mechanism": "NVIDIA PTX/sm90 FP8 Liger-DSA kernels, DoSA exact prefill pruning, treecode repo caveats",
      "consumer": "MI210 QSA prefill/decode",
      "application": "Decline NVIDIA/approx Liger-DSA, defer DoSA until sparse prefill exists, log treecode provenance caveats under K1",
      "disposition": "context-only",
      "ledger_ids": [
        "W1A-A1",
        "W1A-A2",
        "D03-A3"
      ],
      "basis": "Liger-DSA requires sm90 FP8 and is approximate (98.34%); DoSA targets >=512K sparse prefill; treecode HTTP raw is Anubis-gated."
    },
    {
      "scan_id": "S03",
      "source_ref": "intake-4025 (Premix) + intake-4019/4020 (AQUA-KV)",
      "implementation_ref": "llama.cpp@b50185a54 tools/server/server-context.cpp; saved photon-capture Qwen4 KV",
      "mechanism": "Geometric O(log T) ctx-checkpoint spacing + coupled eviction; closed-form linear cross-layer KV prediction",
      "consumer": "Multi-turn hybrid agentic prompt caching and Qwen4 10-layer KV compression",
      "application": "Offline trace replay (KPF-CKPT-GEOMETRIC-RETENTION-1) and offline CPU R^2 probe (AQUAKV-HYBRID-PREDICT-PROBE-1)",
      "disposition": "actionable",
      "ledger_ids": [
        "D02-A2",
        "D04-A1",
        "D04-A2"
      ],
      "basis": "Zero-GPU offline screens isolate portable checkpoint policy and test Qwen4 3-GDN-block linearity before any Colab/kernel spend."
    },
    {
      "scan_id": "S04",
      "source_ref": "intake-4008 (ExLlamaV3 v1.7.4) + intake-4018 (KVCC) + intake-4026 (Downshift)",
      "implementation_ref": "handoffs/active/long-context-program.md (1M=48.11 GiB, 2M=62.19 GiB); llama.cpp q8_0/q4_0 FA",
      "mechanism": "VRAM hot-block slot ring for >2M host offload; 7 KV state ops; bit-plane KIVI nested KV",
      "consumer": "MI210 long-context KV cache",
      "application": "Defer hot-pool offload (>2M trigger) and KVCC (no code); decline incompatible Downshift bit-plane layout",
      "disposition": "context-only",
      "ledger_ids": [
        "D02-A1",
        "D03-A4",
        "D02-A3"
      ],
      "basis": "1M and 2M QSA already fit resident on MI210; KVCC has no public code; Downshift breaks contiguous q8_0/q4_0 FA loads."
    },
    {
      "scan_id": "S05",
      "source_ref": "intake-4011 (PR #34649) + intake-4030 (CASE)",
      "implementation_ref": "llama.cpp@b50185a54 src/llama-context.cpp:2301, src/llama-graph.cpp::build_moe_ffn",
      "mechanism": "Decode threadpool predicate for multi-seq ubatches; contribution-aware equal-budget MoE expert ranking",
      "consumer": "EPYC 9655 Zen 5 CPU MoE decode and concurrent np=4 NUMA launches",
      "application": "Backport 6-line needs_batch_threads() guard and add CASE arm to Zen 5 CPU k-reduction screen",
      "disposition": "actionable",
      "ledger_ids": [
        "D01-A3",
        "D06-A2"
      ],
      "basis": "Latent threadpool bug confirmed at src/llama-context.cpp:2301; CASE tests whether activation-weighted ranking beats gate-only at k=4/6."
    },
    {
      "scan_id": "S06",
      "source_ref": "intake-4009 (#34606) + intake-4010 (llm.asm #265) + intake-4012 (#34639) + intake-4013 (#34584) + intake-4039 (HIGGS) + intake-4041 (CATS)",
      "implementation_ref": "llama.cpp@b50185a54 mmvq.cu, GGML_IQK=1; kernel-champion-and-promotion.md (0.00% HIP graph wall, DP2 +30.43% vs TP2)",
      "mechanism": "gfx906 prepared MMVQ, RDNA2 AQL, IQ2_S tiled reuse, TP2 P2P mailbox, HIGGS lattice, CATS dense sparsity",
      "consumer": "MI210 gfx90a & Zen 5 CPU kernels",
      "application": "Decline 4 overturned/mismatched PRs/methods; defer #34584 TP2 mailbox and HIGGS DP allocation under M2",
      "disposition": "declined",
      "ledger_ids": [
        "D01-A1",
        "D01-A2",
        "D01-A4",
        "D01-A5",
        "W1C-A1",
        "W1C-A3"
      ],
      "basis": "Direct diff & codebase inspection proved gfx906-only gate, 0.00% HIP graph overhead, existing GGML_IQK multi-row coverage, and DP2 > TP2."
    },
    {
      "scan_id": "S07",
      "source_ref": "intake-4023 (2612.17856v1) + intake-4029 (2612.18125v1)",
      "implementation_ref": "handoffs/active/speculative-decoding.md Q38FN CPU MTP d=5 default",
      "mechanism": "Sampled-temperature MTP per-position acceptance decay knee at depth 2",
      "consumer": "EPYC 9655 Zen 5 Qwen3.8-Flash-Next MTP decode",
      "application": "Bounded paired ABBA depth sweep d in {1,2,3,5} at T=0.5-0.7 (Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1)",
      "disposition": "actionable",
      "ledger_ids": [
        "D05-A1",
        "D05-A5"
      ],
      "basis": "Both papers confirm depth-2 knee under sampling matching our MI210 Qwen4 k=2 optimum; Q38FN CPU d=5 untested at sampled T."
    },
    {
      "scan_id": "S08",
      "source_ref": "intake-4024 + intake-4027 (PivotDraft) + intake-4028 (BudgetSpec) + intake-4037 (TableTune) + intake-4038 (InferaSim)",
      "implementation_ref": "handoffs/active/speculative-decoding.md (DF2-CONFIDENCE-TRUNC-SCREEN-1 DROP, np on/off rules, :8070 --no-kv-unified)",
      "mechanism": "Server KV-overflow hazard, FP8 proxy preview, batched graph-bucket K, per-batch tables, MI355X simulator",
      "consumer": "MI210 & EPYC speculative serving",
      "application": "Record --kv-unified HTTP 500 hazard (K1), defer BudgetSpec for np>=4 (M2), decline PivotDraft/TableTune/InferaSim",
      "disposition": "context-only",
      "ledger_ids": [
        "D05-A2",
        "D05-A3",
        "D05-A4",
        "W1B-A1",
        "W1B-A2"
      ],
      "basis": "BudgetSpec applies only to batched np>=4; PivotDraft needs FP8; TableTune already covered by MI210 np table; InferaSim is MI355X-only."
    },
    {
      "scan_id": "S09",
      "source_ref": "intake-4017 (QiMeng-KernelAgent 2612.18369v1)",
      "implementation_ref": "epyc-root scripts/autokernel/primitive_contracts.py; archived AKX-ALL-35/C6 traces",
      "mechanism": "Deterministic Formal Performance Analyzer (data movement, LDS/occupancy, pipeline overlap)",
      "consumer": "AutoKernel CDNA2 gfx90a candidate ranking",
      "application": "Offline gfx90a FPA calibrated on archived traces with held-out rho >= 0.85 gate (AKX-FPA-GFX90A-1)",
      "disposition": "actionable",
      "ledger_ids": [
        "D06-A1"
      ],
      "basis": "Zero-GPU offline calibration tests whether an analytic CDNA2 model predicts measured rocprofv3 speeds."
    },
    {
      "scan_id": "S10",
      "source_ref": "intake-4021 (SearchEvo 2612.15230v1) + intake-4022 (Improving the Improver 2612.14010v2)",
      "implementation_ref": "epyc-orchestrator scripts/autopilot/safety_gate.py, ev14_resolution_band_gate.py, experiment_journal.py:769",
      "mechanism": "3-state + INVALIDATE gate, predeclared expected effect, generation-wise proposer evaluation + stop rule, adaptation-vs-sealed-test gap",
      "consumer": "Live E23 AutoPilot & EVL14 evaluation tower",
      "application": "Four concrete S3 hardening tasks closing verified codebase gaps (EV14-WIRE-INVALIDATE-1, AP-PREDECLARE-EFFECT-1, AP-PROPOSER-GENWISE-EVAL-1, EV-ADAPT-TEST-GAP-1)",
      "disposition": "actionable",
      "ledger_ids": [
        "D07-A1",
        "D07-A2",
        "D07-A3",
        "D07-A4"
      ],
      "basis": "Direct code inspection found 0 hits for ev14/inconclusive_band in safety_gate.py and missing expected_delta / E23 held-out transfer tracking."
    },
    {
      "scan_id": "S11",
      "source_ref": "intake-4031 (MoER 2612.18311v1)",
      "implementation_ref": "llama.cpp@b50185a54 src/llama-graph.cpp; epyc-orchestrator src/routing_decision.py",
      "mechanism": "Device-aggregated internal MoE router logits as supplementary routing features",
      "consumer": "epyc-orchestrator Decision Engine (typed_decisions / SkillBank / hybrid router)",
      "application": "Read-only capture callback + offline held-out shadow replay charging full extraction cost (ROUTE-MOER-SHADOW-1)",
      "disposition": "actionable",
      "ledger_ids": [
        "D06-A3"
      ],
      "basis": "Evaluates marginal held-out accuracy vs existing routing baselines with zero live routing risk."
    },
    {
      "scan_id": "S12",
      "source_ref": "intake-3881 (PiedPiperKV) + intake-4032/4033 (MinCPSD) + intake-4040 (Purified OPSD)",
      "implementation_ref": "handoffs/active/colab-training-program.md (7-16 G4-h committed, G1-G6 gates, Qwen4 RL BLOCKED)",
      "mechanism": "Cross-layer healed KV latents (unchanged v1) and placebo/purified on-policy self-distillation",
      "consumer": "Colab training queue (INF-89)",
      "application": "Record re-encounter caveat and monitor MinCPSD/Purified OPSD at 0 new G4-h (M3)",
      "disposition": "context-only",
      "ledger_ids": [
        "D04-A3",
        "D08-A1",
        "D08-A2",
        "W1C-A2"
      ],
      "basis": "MinCPSD is single-seed n=41 with forgetting 109->98; Purified OPSD conflicts with G1 ban on privileged reference context; 0 new G4-h warranted."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "D01-A1",
      "source": "intake-4009",
      "action": "Verify whether PR #34606 HIP prepared MMVQ dispatch activates on MI210 gfx90a for np=4 or DFlash2 block-16 verify.",
      "terminal_mapping": "decline: dispatch gate is VEGA20 gfx906 only and row cap <=128 excludes MI210 gfx90a decode and DFlash2 block-16 verify"
    },
    {
      "ledger_id": "D01-A2",
      "source": "intake-4010",
      "action": "Assess llm.asm #265 /dev/kfd single-doorbell AQL packet chain against MI210 HIP graph replay overhead.",
      "terminal_mapping": "decline: hand-written RDNA2 wave32 assembly does not port to gfx90a and live rocprofv3 shows 0.00% HIP graph API wall time"
    },
    {
      "ledger_id": "D01-A3",
      "source": "intake-4011",
      "action": "Backport PR #34649 6-line needs_batch_threads() decode-threadpool fix at src/llama-context.cpp:2301 with launch guard before any -t != -tb NUMA recipe.",
      "terminal_mapping": "P3 / TPOOL-NSEQ-GUARD-1"
    },
    {
      "ledger_id": "D01-A4",
      "source": "intake-4012",
      "action": "Assess PR #34639 CPU AVX-512 VNNI IQ2_S multi-row expert weight reuse for Zen 5 IQ4_XS/Q4_K MoE paths.",
      "terminal_mapping": "decline: IQ2_S only in absent ggml-cpu/tiled subsystem while production Zen 5 CPU MoE already uses multi-row GGML_IQK kernels"
    },
    {
      "ledger_id": "D01-A5",
      "source": "intake-4013",
      "action": "Monitor PR #34584 HIP P2P mailbox/peer-pull AllReduce (and prereq #34574) for dual-MI210 tensor parallelism.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D02-A1",
      "source": "intake-4008",
      "action": "Retain ExLlamaV3 v1.7.4 qsa_hot.py claim/fill/map + epoch-stamped VRAM slot ring as deferred reference design for >2M QSA host offload.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D02-A2",
      "source": "intake-4025",
      "action": "Offline multi-turn agentic replay comparing llama-server ctx-checkpoint LRU (+KPF-FIRSTUSER) vs Premix geometric O(log T) spacing and coupled checkpoint+KV eviction.",
      "terminal_mapping": "P2 / KPF-CKPT-GEOMETRIC-RETENTION-1"
    },
    {
      "ledger_id": "D02-A3",
      "source": "intake-4026",
      "action": "Assess Downshift nested INT8/INT4 bit-plane KV runtime primitive for llama.cpp q8_0/q4_0 KV.",
      "terminal_mapping": "decline: bit-plane KIVI asymmetric layout breaks contiguous q8_0/q4_0 FA loads on MI210 and Zen 5 and static np<=4 lacks bursty preemption"
    },
    {
      "ledger_id": "D03-A1",
      "source": "intake-4014",
      "action": "Offline CPU recall-vs-FLOP screen of FP16 query-group/head-group prefill scoring on captured Qwen4 10-layer QSA idxk tensors at 256K/1M.",
      "terminal_mapping": "P1 / QSA-LIGER-GROUPING-RECALL-SCREEN-1"
    },
    {
      "ledger_id": "D03-A2",
      "source": "intake-4015",
      "action": "Add BIRCH-drop, BIRCH-p0 monopole, and BIRCH-hp damped quadrupole offline arms into Qwen3.8-27B 32K LOD-OFFLINE-FRONTIER captured-KV harness at matched 8-12% bytes.",
      "terminal_mapping": "P1 / BIRCH-FARFIELD-OFFLINE-ARM-1"
    },
    {
      "ledger_id": "D03-A3",
      "source": "intake-4016",
      "action": "Record treecode-attention code inspection caveats (Anubis PoW HTTP gate not bypassed; damped log(cosh)/tanh kernel; host syncs in builder/flush) alongside intake-4015.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D03-A4",
      "source": "intake-4018",
      "action": "Retain KVCC 7 state-op inventory (load/store/read_manifest/commit_manifest/record/read/match) as a KV-mutation review checklist; reopen only if code ships.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D04-A1",
      "source": "intake-4019",
      "action": "Offline CPU closed-form linear predictability probe (R^2) on saved Qwen4-35B-A3B 10 global-layer photon-capture K/V tensors across 3-GDN-block gaps (0 G4-h).",
      "terminal_mapping": "P2 / AQUAKV-HYBRID-PREDICT-PROBE-1"
    },
    {
      "ledger_id": "D04-A2",
      "source": "intake-4020",
      "action": "Verify AQUA-KV repo kernel status (no inference kernels, uint8 4-bit storage, CUDA-only WHT/FLUTE) gating AQUAKV-HYBRID-PREDICT-PROBE-1 before any port.",
      "terminal_mapping": "P2 / AQUAKV-HYBRID-PREDICT-PROBE-1"
    },
    {
      "ledger_id": "D04-A3",
      "source": "intake-3881",
      "action": "Record 2026-12-14 PiedPiperKV re-encounter (still v1; poster 131GB->3GB omits 1.6-2.3x slower decode and 268 MB maps) with zero change to COLAB-PHOTON-KV-COMPRESSOR-27B-1.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D05-A1",
      "source": "intake-4023",
      "action": "Sampled-temperature (T=0.5-0.7) Zen 5 48T/96T paired ABBA MTP depth sweep d in {1,2,3,5} on Qwen3.8-Flash-Next verifying the depth-2 knee.",
      "terminal_mapping": "P4 / Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1"
    },
    {
      "ledger_id": "D05-A2",
      "source": "intake-4024",
      "action": "Record upstream llama-server --kv-unified KV-overflow HTTP 500 admission hazard from qwen4-h100-serving raw logs (--no-kv-unified stays mandatory).",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D05-A3",
      "source": "intake-4027",
      "action": "Evaluate PivotDraft FP8-proxy speculative preview for MI210 gfx90a and EPYC 9655.",
      "terminal_mapping": "decline: requires native FP8 proxy unavailable on gfx90a plus second weight copy and GDN state forking for only 9.3-13.9% vs tuned trees"
    },
    {
      "ledger_id": "D05-A4",
      "source": "intake-4028",
      "action": "Defer BudgetSpec graph-bucket-aware batch-global K controller (solves HIP-graph thrash only at batched np>=4) until speculative serving activates at np>=4.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D05-A5",
      "source": "intake-4029",
      "action": "Pair MTP acceptance-curve decay audit with Q38FN sampled-temperature depth sweep (confirms MI210 Qwen4 k=2 knee).",
      "terminal_mapping": "P4 / Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1"
    },
    {
      "ledger_id": "D06-A1",
      "source": "intake-4017",
      "action": "Build and calibrate an offline deterministic gfx90a Formal Performance Analyzer against archived AKX-ALL-35/C6 rocprofv3 traces (held-out rho >= 0.85 gate).",
      "terminal_mapping": "P5 / AKX-FPA-GFX90A-1"
    },
    {
      "ledger_id": "D06-A2",
      "source": "intake-4030",
      "action": "Add equal-budget k in {4,6} CASE contribution-aware ranking arm alongside gate-only top-k (with/without token-alpha) in Zen 5 CPU MoE screen.",
      "terminal_mapping": "P3 / MOE-CASE-ALPHA-1"
    },
    {
      "ledger_id": "D06-A3",
      "source": "intake-4031",
      "action": "Prototype read-only Qwen4-35B-A3B router-logit capture hook and offline held-out shadow replay as supplementary features inside typed_decisions/SkillBank/hybrid routing.",
      "terminal_mapping": "P7 / ROUTE-MOER-SHADOW-1"
    },
    {
      "ledger_id": "D07-A1",
      "source": "intake-4021",
      "action": "Wire existing EV-14b 3-state resolution-band gate into safety_gate.py and add SearchEvo explicit INVALIDATE verdict for infra/missingness failures.",
      "terminal_mapping": "P6 / EV14-WIRE-INVALIDATE-1"
    },
    {
      "ledger_id": "D07-A2",
      "source": "intake-4021",
      "action": "Add required pre-run expected_signal/expected_delta fields to AutoPilot experiment_journal.py trial records with post-gate realized-vs-expected calibration.",
      "terminal_mapping": "P6 / AP-PREDECLARE-EFFECT-1"
    },
    {
      "ledger_id": "D07-A3",
      "source": "intake-4022",
      "action": "Build offline generation-wise E23 proposer/controller evaluation script against fixed reference + A/A noise band with consecutive-regression stop rule.",
      "terminal_mapping": "P6 / AP-PROPOSER-GENWISE-EVAL-1"
    },
    {
      "ledger_id": "D07-A4",
      "source": "intake-4022",
      "action": "Extend EVL14 zero-overlap held-out split audit from skills to E23 config champions reporting adaptation-vs-sealed-test delta.",
      "terminal_mapping": "P6 / EV-ADAPT-TEST-GAP-1"
    },
    {
      "ledger_id": "D08-A1",
      "source": "intake-4032",
      "action": "Keep MinCPSD unqueued/monitor in colab-training-program (0 G4-h; single-seed n=41, forgetting 109->98; retain placebo-context logit delta as optional G1/G4 diagnostic).",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D08-A2",
      "source": "intake-4033",
      "action": "Keep jimmylihui/MinCPSD repo unqueued/monitor (NVIDIA-only launchers, external OpenRouter black-box teacher).",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "W1A-A1",
      "source": "intake-4034",
      "action": "Assess cloned sjyouuuuug/Liger-DSA kernels for gfx90a QSA indexer.",
      "terminal_mapping": "decline: NVIDIA inline PTX and sm90 FP8 DeepGEMM decode histogram cannot run on gfx90a and 98.34% recall violates bit-exact QSA bar"
    },
    {
      "ledger_id": "W1A-A2",
      "source": "intake-4035",
      "action": "Defer DoSA certified exact top-k pruning until sparse QSA/DSA prefill replaces dense QK^T+mask at >=512K.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "W1A-A3",
      "source": "intake-4036",
      "action": "Dump QSA indexer scores at 32K/256K/704K (building on measured 0.604/0.547 overlap) and prototype bit-exact wave64 HIP GVR k_top_k_w34c replacement.",
      "terminal_mapping": "P1 / QSA-GVR-TOPK-1"
    },
    {
      "ledger_id": "W1B-A1",
      "source": "intake-4037",
      "action": "Assess TableTune measured per-batch draft-length tables against existing empirical MI210 np rules.",
      "terminal_mapping": "decline: empirical MI210 np on/off draft rules already held in speculative-decoding and finer per-np replay dropped below +5% gate"
    },
    {
      "ledger_id": "W1B-A2",
      "source": "intake-4038",
      "action": "Assess ROCm InferaSim for MI210 gfx90a serving simulation.",
      "terminal_mapping": "decline: MI355X only with zero MI210 coverage, unreleased code, and restrictive non-commercial license"
    },
    {
      "ledger_id": "W1C-A1",
      "source": "intake-4039",
      "action": "Defer HIGGS Hadamard+Gaussian-lattice format (no ROCm/CPU FLUTE kernel); retain DP per-layer sensitivity allocation as --tensor-type reference.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "W1C-A2",
      "source": "intake-4040",
      "action": "Keep Purified OPSD unqueued/monitor in colab-training-program (0 G4-h; keeps privileged reference context conflicting with G1; revisit only if pilot un-held).",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "W1C-A3",
      "source": "intake-4041",
      "action": "Assess CATS activation thresholding sparsity for MI210/EPYC MoE inference.",
      "terminal_mapping": "decline: dense-model 50% activation sparsity on CUDA Triton is superseded by CASE and breaks contiguous quantized MoE block loads"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Perform research-intake on the Dec 14 Monday morning brief (27 external sources, 3 operator-requested X posts, 0 inline sources). Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "All 27 submitted sources deduped (1 re-encounter intake-3881 + 26 new intake-4008..4033) plus 8 Stage-2b Wave-1 expansions (intake-4034..4041) dived across 11 multi-provider deep dives; every verified opportunity grounded into P1-P7, M1-M3, K1, and 9 explicit declines."
    }
  ],
  "outcome_reviews": {
    "D01-A1": {
      "required_outcome": "Verify whether PR #34606 HIP prepared MMVQ dispatch activates on MI210 gfx90a for np=4 or DFlash2 block-16 verify.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: dispatch gate is VEGA20 gfx906 only and row cap <=128 excludes MI210 gfx90a decode and DFlash2 block-16 verify: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D01-A2": {
      "required_outcome": "Assess llm.asm #265 /dev/kfd single-doorbell AQL packet chain against MI210 HIP graph replay overhead.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: hand-written RDNA2 wave32 assembly does not port to gfx90a and live rocprofv3 shows 0.00% HIP graph API wall time: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D01-A3": {
      "required_outcome": "Backport PR #34649 6-line needs_batch_threads() decode-threadpool fix at src/llama-context.cpp:2301 with launch guard before any -t != -tb NUMA recipe.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['TPOOL-NSEQ-GUARD-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/numa-placement-and-contention.md",
          "task_id": "TPOOL-NSEQ-GUARD-1",
          "task_text": "- [ ] **TPOOL-NSEQ-GUARD-1** [inference] Backport upstream PR #34649's 6-line needs_batch_threads() decode-threadpool selector to v13.1 src/llama-context.cpp:2301 (replacing latent ubatch.n_tokens > 1 bug) and add a unit/launch guard verifying pure multi-sequence decode routes to threadpool (-t) whenever -t != -tb.",
          "acceptance": "Patched v13.1 passes targeted multi-sequence threadpool selection unit test under -t != -tb with zero behavioral change on current -t == -tb production configs."
        }
      ]
    },
    "D01-A4": {
      "required_outcome": "Assess PR #34639 CPU AVX-512 VNNI IQ2_S multi-row expert weight reuse for Zen 5 IQ4_XS/Q4_K MoE paths.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: IQ2_S only in absent ggml-cpu/tiled subsystem while production Zen 5 CPU MoE already uses multi-row GGML_IQK kernels: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D01-A5": {
      "required_outcome": "Monitor PR #34584 HIP P2P mailbox/peer-pull AllReduce (and prereq #34574) for dual-MI210 tensor parallelism.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D02-A1": {
      "required_outcome": "Retain ExLlamaV3 v1.7.4 qsa_hot.py claim/fill/map + epoch-stamped VRAM slot ring as deferred reference design for >2M QSA host offload.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D02-A2": {
      "required_outcome": "Offline multi-turn agentic replay comparing llama-server ctx-checkpoint LRU (+KPF-FIRSTUSER) vs Premix geometric O(log T) spacing and coupled checkpoint+KV eviction.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['KPF-CKPT-GEOMETRIC-RETENTION-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KPF-CKPT-GEOMETRIC-RETENTION-1",
          "task_text": "- [ ] **KPF-CKPT-GEOMETRIC-RETENTION-1** [non-inference] Run an offline replay screen on saved multi-turn agentic prompt traces comparing llama-server ctx-checkpoint LRU (+ KPF-FIRSTUSER) against Premix's geometric O(log T) spacing rule (p - q >= (T - p)/2) and coupled checkpoint+KV-tail eviction at small --ctx-checkpoints (GO >=15% re-prefill token reduction, else DROP).",
          "acceptance": "Offline trace replay logs re-prefill token counts across --ctx-checkpoints budgets and records GO (>=15% re-prefill reduction) or DROP."
        }
      ]
    },
    "D02-A3": {
      "required_outcome": "Assess Downshift nested INT8/INT4 bit-plane KV runtime primitive for llama.cpp q8_0/q4_0 KV.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: bit-plane KIVI asymmetric layout breaks contiguous q8_0/q4_0 FA loads on MI210 and Zen 5 and static np<=4 lacks bursty preemption: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D03-A1": {
      "required_outcome": "Offline CPU recall-vs-FLOP screen of FP16 query-group/head-group prefill scoring on captured Qwen4 10-layer QSA idxk tensors at 256K/1M.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['QSA-LIGER-GROUPING-RECALL-SCREEN-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "QSA-LIGER-GROUPING-RECALL-SCREEN-1",
          "task_text": "- [ ] **QSA-LIGER-GROUPING-RECALL-SCREEN-1** [non-inference] Run an offline CPU screen (pinned taskset -c 20-23, zero champion contact) on captured Qwen4-35B-A3B 10-layer QSA idxk pooled keys at 256K and 1M measuring top-k recall of FP16 query-group and head-group prefill scoring vs exact baseline (GO >=99.5% recall at >=2x scoring FLOP reduction, else DROP).",
          "acceptance": "Offline CPU screen on captured Qwen4 256K/1M QSA idxk tensors reports exact recall and FLOP reduction with GO (>=99.5% recall, >=2x FLOP cut) or DROP."
        }
      ]
    },
    "D03-A2": {
      "required_outcome": "Add BIRCH-drop, BIRCH-p0 monopole, and BIRCH-hp damped quadrupole offline arms into Qwen3.8-27B 32K LOD-OFFLINE-FRONTIER captured-KV harness at matched 8-12% bytes.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['BIRCH-FARFIELD-OFFLINE-ARM-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "BIRCH-FARFIELD-OFFLINE-ARM-1",
          "task_text": "- [ ] **BIRCH-FARFIELD-OFFLINE-ARM-1** [non-inference] Add BIRCH-drop, BIRCH-p0 monopole, and BIRCH-hp damped log(cosh)/tanh quadrupole arms to the existing offline Qwen3.8-27B 32K LOD-OFFLINE-FRONTIER captured-KV harness at matched KV byte budgets (8-12% KV bytes) against AM-beta and hard pruning (GO >=5x KL reduction over matched-byte hard pruning at <=+2% byte overhead, else DROP).",
          "acceptance": "Offline CPU frontier receipt on captured Qwen3.8-27B 32K KV compares BIRCH-drop/p0/hp against AM-beta and hard pruning with GO (>=5x KL reduction at <=+2% bytes) or DROP."
        }
      ]
    },
    "D03-A3": {
      "required_outcome": "Record treecode-attention code inspection caveats (Anubis PoW HTTP gate not bypassed; damped log(cosh)/tanh kernel; host syncs in builder/flush) alongside intake-4015.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D03-A4": {
      "required_outcome": "Retain KVCC 7 state-op inventory (load/store/read_manifest/commit_manifest/record/read/match) as a KV-mutation review checklist; reopen only if code ships.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D04-A1": {
      "required_outcome": "Offline CPU closed-form linear predictability probe (R^2) on saved Qwen4-35B-A3B 10 global-layer photon-capture K/V tensors across 3-GDN-block gaps (0 G4-h).",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AQUAKV-HYBRID-PREDICT-PROBE-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "AQUAKV-HYBRID-PREDICT-PROBE-1",
          "task_text": "- [ ] **AQUAKV-HYBRID-PREDICT-PROBE-1** [non-inference] Using existing offline photon-capture K/V tensors for Qwen4-35B-A3B's 10 global-attention layers (each separated by 3 GDN+MoE blocks), fit closed-form linear ridge predictors from reconstructed layer l-1 to layer l pre-RoPE K and V to measure cross-layer explained variance R^2 (GO K R^2 >= 0.80 before any Colab or HIP kernel spend, else DROP).",
          "acceptance": "Offline CPU probe prints per-layer K and V explained variance R^2 on Qwen4-35B-A3B captured KV and closes GO (K R^2 >= 0.80) or DROP with zero GPU/Colab spend."
        }
      ]
    },
    "D04-A2": {
      "required_outcome": "Verify AQUA-KV repo kernel status (no inference kernels, uint8 4-bit storage, CUDA-only WHT/FLUTE) gating AQUAKV-HYBRID-PREDICT-PROBE-1 before any port.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AQUAKV-HYBRID-PREDICT-PROBE-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "AQUAKV-HYBRID-PREDICT-PROBE-1",
          "task_text": "- [ ] **AQUAKV-HYBRID-PREDICT-PROBE-1** [non-inference] Using existing offline photon-capture K/V tensors for Qwen4-35B-A3B's 10 global-attention layers (each separated by 3 GDN+MoE blocks), fit closed-form linear ridge predictors from reconstructed layer l-1 to layer l pre-RoPE K and V to measure cross-layer explained variance R^2 (GO K R^2 >= 0.80 before any Colab or HIP kernel spend, else DROP).",
          "acceptance": "Offline CPU probe prints per-layer K and V explained variance R^2 on Qwen4-35B-A3B captured KV and closes GO (K R^2 >= 0.80) or DROP with zero GPU/Colab spend."
        }
      ]
    },
    "D04-A3": {
      "required_outcome": "Record 2026-12-14 PiedPiperKV re-encounter (still v1; poster 131GB->3GB omits 1.6-2.3x slower decode and 268 MB maps) with zero change to COLAB-PHOTON-KV-COMPRESSOR-27B-1.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D05-A1": {
      "required_outcome": "Sampled-temperature (T=0.5-0.7) Zen 5 48T/96T paired ABBA MTP depth sweep d in {1,2,3,5} on Qwen3.8-Flash-Next verifying the depth-2 knee.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1",
          "task_text": "- [ ] **Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1** [inference] Run a bounded Zen 5 48T/96T paired ABBA MTP depth sweep d in {1, 2, 3, 5} on Qwen3.8-Flash-Next at sampled temperatures T=0.5-0.7 across chat and code prompts (testing whether the MTP depth-2 knee observed in 2612.17856 and 2612.18125 improves tok/s over our current d=5 default under sampled orchestrator traffic; GO >=3% paired tok/s, else keep d=5).",
          "acceptance": "Paired Zen 5 ABBA receipt on Q38FN at T=0.5-0.7 logs acceptance curves and tok/s across d={1,2,3,5}, switching default only if >=3% paired speedup."
        }
      ]
    },
    "D05-A2": {
      "required_outcome": "Record upstream llama-server --kv-unified KV-overflow HTTP 500 admission hazard from qwen4-h100-serving raw logs (--no-kv-unified stays mandatory).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D05-A3": {
      "required_outcome": "Evaluate PivotDraft FP8-proxy speculative preview for MI210 gfx90a and EPYC 9655.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: requires native FP8 proxy unavailable on gfx90a plus second weight copy and GDN state forking for only 9.3-13.9% vs tuned trees: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D05-A4": {
      "required_outcome": "Defer BudgetSpec graph-bucket-aware batch-global K controller (solves HIP-graph thrash only at batched np>=4) until speculative serving activates at np>=4.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D05-A5": {
      "required_outcome": "Pair MTP acceptance-curve decay audit with Q38FN sampled-temperature depth sweep (confirms MI210 Qwen4 k=2 knee).",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1",
          "task_text": "- [ ] **Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1** [inference] Run a bounded Zen 5 48T/96T paired ABBA MTP depth sweep d in {1, 2, 3, 5} on Qwen3.8-Flash-Next at sampled temperatures T=0.5-0.7 across chat and code prompts (testing whether the MTP depth-2 knee observed in 2612.17856 and 2612.18125 improves tok/s over our current d=5 default under sampled orchestrator traffic; GO >=3% paired tok/s, else keep d=5).",
          "acceptance": "Paired Zen 5 ABBA receipt on Q38FN at T=0.5-0.7 logs acceptance curves and tok/s across d={1,2,3,5}, switching default only if >=3% paired speedup."
        }
      ]
    },
    "D06-A1": {
      "required_outcome": "Build and calibrate an offline deterministic gfx90a Formal Performance Analyzer against archived AKX-ALL-35/C6 rocprofv3 traces (held-out rho >= 0.85 gate).",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AKX-FPA-GFX90A-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-FPA-GFX90A-1",
          "task_text": "- [ ] **AKX-FPA-GFX90A-1** [non-inference] Build an offline deterministic gfx90a (CDNA2: 104 CU, wave64, 64 KiB LDS, 1.6 TB/s HBM2e, MFMA rates) Formal Performance Analyzer calibrated on existing AKX-ALL-35 and C6 rocprofv3 kernel traces, validating held-out Spearman rank correlation before any AutoKernel loop integration (GO held-out rho >= 0.85, else DROP; retired AutoKernel loop hold stays active).",
          "acceptance": "Offline gfx90a FPA passes targeted pytest + ruff clean and achieves held-out Spearman rho >= 0.85 on archived AKX-ALL-35/C6 traces (else DROP)."
        }
      ]
    },
    "D06-A2": {
      "required_outcome": "Add equal-budget k in {4,6} CASE contribution-aware ranking arm alongside gate-only top-k (with/without token-alpha) in Zen 5 CPU MoE screen.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['MOE-CASE-ALPHA-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "MOE-CASE-ALPHA-1",
          "task_text": "- [ ] **MOE-CASE-ALPHA-1** [inference] Add an equal-budget k in {4, 6} CASE contribution-aware expert ranking arm (combining router weight and activation/down-proj norm estimate, preserving shared expert) alongside gate-only top-k with and without LLAMA_MOE_TOKEN_ALPHA_KTRAIN on Zen 5 CPU Qwen4-35B-A3B and Qwen3.8-Flash-Next, measuring estimator bytes, KLD, Tool-JSON accuracy, and paired ABBA tg (GO >=+2 pp Tool-JSON or <=0.5x KLD vs gate-only at <=2% tg cost, else DROP).",
          "acceptance": "Paired Zen 5 ABBA + KLD + Tool-JSON receipt on Qwen4-35B-A3B and Q38FN files GO (>=+2 pp Tool-JSON or <=0.5x KLD vs gate-only at <=2% tg overhead) or DROP."
        }
      ]
    },
    "D06-A3": {
      "required_outcome": "Prototype read-only Qwen4-35B-A3B router-logit capture hook and offline held-out shadow replay as supplementary features inside typed_decisions/SkillBank/hybrid routing.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['ROUTE-MOER-SHADOW-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "ROUTE-MOER-SHADOW-1",
          "task_text": "- [ ] **ROUTE-MOER-SHADOW-1** [inference] Prototype a read-only experimental callback capturing aggregated Qwen4-35B-A3B internal MoE router logits (accounting for exact extraction/transfer/prefill overhead) and run an offline shadow replay on frozen held-out prompts evaluating MoER features as additional evidence inside our existing typed_decisions/SkillBank/hybrid router vs incumbent baselines (reporting abstention/invalid denominator, latency, and held-out quality; zero live routing mutation).",
          "acceptance": "Offline shadow replay receipt logs extraction latency, abstention/invalid denominator, and held-out routing accuracy vs incumbent hybrid/typed_decisions/SkillBank baselines with GO/DROP verdict."
        }
      ]
    },
    "D07-A1": {
      "required_outcome": "Wire existing EV-14b 3-state resolution-band gate into safety_gate.py and add SearchEvo explicit INVALIDATE verdict for infra/missingness failures.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['EV14-WIRE-INVALIDATE-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EV14-WIRE-INVALIDATE-1",
          "task_text": "- [ ] **EV14-WIRE-INVALIDATE-1** [non-inference] Wire the already-built EV-14b 3-state resolution-band gate (PASS/INCONCLUSIVE_BAND/FAIL in ev14_resolution_band_gate.py) into epyc-orchestrator safety_gate.py (currently 0 hits) and add SearchEvo's explicit INVALIDATE verdict for infra_failed or widespread-missingness trials so corrupted runs re-execute instead of counting as Accept or Reject.",
          "acceptance": "safety_gate.py imports and enforces EV-14b + INVALIDATE with targeted pytest passing across all four verdict branches and ruff clean."
        }
      ]
    },
    "D07-A2": {
      "required_outcome": "Add required pre-run expected_signal/expected_delta fields to AutoPilot experiment_journal.py trial records with post-gate realized-vs-expected calibration.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AP-PREDECLARE-EFFECT-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AP-PREDECLARE-EFFECT-1",
          "task_text": "- [ ] **AP-PREDECLARE-EFFECT-1** [non-inference] Add a required pre-run expected_signal and expected_delta schema field to AutoPilot trial records in epyc-orchestrator experiment_journal.py (currently absent) and emit a post-gate realized-vs-expected calibration summary, validated via offline replay on persisted E23 trials.",
          "acceptance": "Updated experiment_journal.py schema passes backward-compatibility and calibration-summary pytest suite on persisted E23 journal fixtures with ruff clean."
        }
      ]
    },
    "D07-A3": {
      "required_outcome": "Build offline generation-wise E23 proposer/controller evaluation script against fixed reference + A/A noise band with consecutive-regression stop rule.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AP-PROPOSER-GENWISE-EVAL-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AP-PROPOSER-GENWISE-EVAL-1",
          "task_text": "- [ ] **AP-PROPOSER-GENWISE-EVAL-1** [non-inference] Build an offline replay-only generation-wise proposer/controller evaluation script for E23 AutoPilot scoring every saved proposer era against one fixed reference configuration on a sealed split, emitting the full per-generation series (not first-vs-last) against an A/A noise floor plus a consecutive-regression stop rule.",
          "acceptance": "Offline E23 generation-wise replay script runs on saved trial logs, outputs full series + stop-rule verdict, and passes targeted pytest + ruff clean."
        }
      ]
    },
    "D07-A4": {
      "required_outcome": "Extend EVL14 zero-overlap held-out split audit from skills to E23 config champions reporting adaptation-vs-sealed-test delta.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['EV-ADAPT-TEST-GAP-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EV-ADAPT-TEST-GAP-1",
          "task_text": "- [ ] **EV-ADAPT-TEST-GAP-1** [non-inference] Extend EVL14's zero-overlap held-out split audit from SkillBank skills to E23 AutoPilot config champions by computing and logging the adaptation-split vs sealed-test-split delta for every accepted champion and flagging non-transferring overfit wins.",
          "acceptance": "Adaptation-vs-sealed-test gap reporter runs cleanly over E23 champion checkpoints, flags non-transferring wins, and passes targeted pytest + ruff clean."
        }
      ]
    },
    "D08-A1": {
      "required_outcome": "Keep MinCPSD unqueued/monitor in colab-training-program (0 G4-h; single-seed n=41, forgetting 109->98; retain placebo-context logit delta as optional G1/G4 diagnostic).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D08-A2": {
      "required_outcome": "Keep jimmylihui/MinCPSD repo unqueued/monitor (NVIDIA-only launchers, external OpenRouter black-box teacher).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1A-A1": {
      "required_outcome": "Assess cloned sjyouuuuug/Liger-DSA kernels for gfx90a QSA indexer.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: NVIDIA inline PTX and sm90 FP8 DeepGEMM decode histogram cannot run on gfx90a and 98.34% recall violates bit-exact QSA bar: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1A-A2": {
      "required_outcome": "Defer DoSA certified exact top-k pruning until sparse QSA/DSA prefill replaces dense QK^T+mask at >=512K.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1A-A3": {
      "required_outcome": "Dump QSA indexer scores at 32K/256K/704K (building on measured 0.604/0.547 overlap) and prototype bit-exact wave64 HIP GVR k_top_k_w34c replacement.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['QSA-GVR-TOPK-1'] with mechanically checkable done-when and GO/DROP thresholds.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "QSA-GVR-TOPK-1",
          "task_text": "- [ ] **QSA-GVR-TOPK-1** [inference] Dump QSA indexer scores alongside indices on Qwen4-35B-A3B at 32K/256K/704K (extending our measured 0.604/0.547 consecutive-step top-k overlap) to verify Guess-Verify-Refine threshold margins and multi-row MTP/DFlash2 batching, then prototype a wave64 ballot-free HIP k_top_k_w34c replacement gated at N>=16K with 32/32 KLD=0 bit-exactness and >=1.4x kernel speedup.",
          "acceptance": "QSA indexer score replay and wave64 HIP GVR top-k prototype pass 32/32 KLD=0 bit-exactness on MI210 at 256K/704K with >=1.4x top-k kernel speedup (else DROP)."
        }
      ]
    },
    "W1B-A1": {
      "required_outcome": "Assess TableTune measured per-batch draft-length tables against existing empirical MI210 np rules.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: empirical MI210 np on/off draft rules already held in speculative-decoding and finer per-np replay dropped below +5% gate: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1B-A2": {
      "required_outcome": "Assess ROCm InferaSim for MI210 gfx90a serving simulation.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: MI355X only with zero MI210 coverage, unreleased code, and restrictive non-commercial license: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1C-A1": {
      "required_outcome": "Defer HIGGS Hadamard+Gaussian-lattice format (no ROCm/CPU FLUTE kernel); retain DP per-layer sensitivity allocation as --tensor-type reference.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1C-A2": {
      "required_outcome": "Keep Purified OPSD unqueued/monitor in colab-training-program (0 G4-h; keeps privileged reference context conflicting with G1; revisit only if pilot un-held).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1C-A3": {
      "required_outcome": "Assess CATS activation thresholding sparsity for MI210/EPYC MoE inference.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: dense-model 50% activation sparsity on CUDA Triton is superseded by CASE and breaks contiguous quantized MoE block loads: grounded against v13.1@b50185a54, epyc-orchestrator, and active handoffs with zero silent drop.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **QSA-GVR-TOPK-1** [inference] Dump QSA indexer scores alongside indices on Qwen4-35B-A3B at 32K/256K/704K (extending our measured 0.604/0.547 consecutive-step top-k overlap) to verify Guess-Verify-Refine threshold margins and multi-row MTP/DFlash2 batching, then prototype a wave64 ballot-free HIP k_top_k_w34c replacement gated at N>=16K with 32/32 KLD=0 bit-exactness and >=1.4x kernel speedup."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **QSA-LIGER-GROUPING-RECALL-SCREEN-1** [non-inference] Run an offline CPU screen (pinned taskset -c 20-23, zero champion contact) on captured Qwen4-35B-A3B 10-layer QSA idxk pooled keys at 256K and 1M measuring top-k recall of FP16 query-group and head-group prefill scoring vs exact baseline (GO >=99.5% recall at >=2x scoring FLOP reduction, else DROP)."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **BIRCH-FARFIELD-OFFLINE-ARM-1** [non-inference] Add BIRCH-drop, BIRCH-p0 monopole, and BIRCH-hp damped log(cosh)/tanh quadrupole arms to the existing offline Qwen3.8-27B 32K LOD-OFFLINE-FRONTIER captured-KV harness at matched KV byte budgets (8-12% KV bytes) against AM-beta and hard pruning (GO >=5x KL reduction over matched-byte hard pruning at <=+2% byte overhead, else DROP)."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KPF-CKPT-GEOMETRIC-RETENTION-1** [non-inference] Run an offline replay screen on saved multi-turn agentic prompt traces comparing llama-server ctx-checkpoint LRU (+ KPF-FIRSTUSER) against Premix's geometric O(log T) spacing rule (p - q >= (T - p)/2) and coupled checkpoint+KV-tail eviction at small --ctx-checkpoints (GO >=15% re-prefill token reduction, else DROP)."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **AQUAKV-HYBRID-PREDICT-PROBE-1** [non-inference] Using existing offline photon-capture K/V tensors for Qwen4-35B-A3B's 10 global-attention layers (each separated by 3 GDN+MoE blocks), fit closed-form linear ridge predictors from reconstructed layer l-1 to layer l pre-RoPE K and V to measure cross-layer explained variance R^2 (GO K R^2 >= 0.80 before any Colab or HIP kernel spend, else DROP)."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **MOE-CASE-ALPHA-1** [inference] Add an equal-budget k in {4, 6} CASE contribution-aware expert ranking arm (combining router weight and activation/down-proj norm estimate, preserving shared expert) alongside gate-only top-k with and without LLAMA_MOE_TOKEN_ALPHA_KTRAIN on Zen 5 CPU Qwen4-35B-A3B and Qwen3.8-Flash-Next, measuring estimator bytes, KLD, Tool-JSON accuracy, and paired ABBA tg (GO >=+2 pp Tool-JSON or <=0.5x KLD vs gate-only at <=2% tg cost, else DROP)."
    },
    {
      "owner": "handoffs/active/numa-placement-and-contention.md",
      "task_text": "- [ ] **TPOOL-NSEQ-GUARD-1** [inference] Backport upstream PR #34649's 6-line needs_batch_threads() decode-threadpool selector to v13.1 src/llama-context.cpp:2301 (replacing latent ubatch.n_tokens > 1 bug) and add a unit/launch guard verifying pure multi-sequence decode routes to threadpool (-t) whenever -t != -tb."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1** [inference] Run a bounded Zen 5 48T/96T paired ABBA MTP depth sweep d in {1, 2, 3, 5} on Qwen3.8-Flash-Next at sampled temperatures T=0.5-0.7 across chat and code prompts (testing whether the MTP depth-2 knee observed in 2612.17856 and 2612.18125 improves tok/s over our current d=5 default under sampled orchestrator traffic; GO >=3% paired tok/s, else keep d=5)."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-FPA-GFX90A-1** [non-inference] Build an offline deterministic gfx90a (CDNA2: 104 CU, wave64, 64 KiB LDS, 1.6 TB/s HBM2e, MFMA rates) Formal Performance Analyzer calibrated on existing AKX-ALL-35 and C6 rocprofv3 kernel traces, validating held-out Spearman rank correlation before any AutoKernel loop integration (GO held-out rho >= 0.85, else DROP; retired AutoKernel loop hold stays active)."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EV14-WIRE-INVALIDATE-1** [non-inference] Wire the already-built EV-14b 3-state resolution-band gate (PASS/INCONCLUSIVE_BAND/FAIL in ev14_resolution_band_gate.py) into epyc-orchestrator safety_gate.py (currently 0 hits) and add SearchEvo's explicit INVALIDATE verdict for infra_failed or widespread-missingness trials so corrupted runs re-execute instead of counting as Accept or Reject."
    },
    {
      "owner": "handoffs/active/autopilot-program.md",
      "task_text": "- [ ] **AP-PREDECLARE-EFFECT-1** [non-inference] Add a required pre-run expected_signal and expected_delta schema field to AutoPilot trial records in epyc-orchestrator experiment_journal.py (currently absent) and emit a post-gate realized-vs-expected calibration summary, validated via offline replay on persisted E23 trials."
    },
    {
      "owner": "handoffs/active/autopilot-program.md",
      "task_text": "- [ ] **AP-PROPOSER-GENWISE-EVAL-1** [non-inference] Build an offline replay-only generation-wise proposer/controller evaluation script for E23 AutoPilot scoring every saved proposer era against one fixed reference configuration on a sealed split, emitting the full per-generation series (not first-vs-last) against an A/A noise floor plus a consecutive-regression stop rule."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EV-ADAPT-TEST-GAP-1** [non-inference] Extend EVL14's zero-overlap held-out split audit from SkillBank skills to E23 AutoPilot config champions by computing and logging the adaptation-split vs sealed-test-split delta for every accepted champion and flagging non-transferring overfit wins."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **ROUTE-MOER-SHADOW-1** [inference] Prototype a read-only experimental callback capturing aggregated Qwen4-35B-A3B internal MoE router logits (accounting for exact extraction/transfer/prefill overhead) and run an offline shadow replay on frozen held-out prompts evaluating MoER features as additional evidence inside our existing typed_decisions/SkillBank/hybrid router vs incumbent baselines (reporting abstention/invalid denominator, latency, and held-out quality; zero live routing mutation)."
    }
  ]
}
```
