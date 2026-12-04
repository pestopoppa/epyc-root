# Dec 4, 2026 Morning Brief (`Qwen4-35B-A3B` top priority) — Stage-3 Audited Action Plan (Pre-Approval)

**Status:** PROPOSED (serialized from the main-thread Neon XHigh blueprint — awaiting operator approval before Stage 4; **zero writes** to `handoffs/`, `*-index.md`, `dashboard/`, `progress/`, `epyc-orchestrator/` or `epyc-llama/`).
**format_version:** 2 · **Session:** `dec04-2026-morning-brief` · **Lane head:** `epyc-root@5c00afcea` (`5c00afcea55ad5593770f39084647bcb210fd2de`).
**Repo HEADs grounded:** `epyc-llama@32a68f0` (`production-consolidated-v11`, frozen; worktrees `s1-postv11-gpu-20261203@3a920ca`, `s1-p6-specfit-20261204@429aab7`), `epyc-orchestrator@ab2f9aa`, `epyc-inference-research@ed80dce`.
**Hardware targets (dual-HW binding):** AMD EPYC 9655 (Zen 5, 96C/192T, AVX-512BW/VNNI, 12x96 GiB = 1,152 GiB DDR5-5600 NPS4, ~486-539 GB/s, 4x24T/48T/96T) **and** AMD Instinct MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, 64 GiB HBM2e, no FP8/FP4 MFMA, ~24 GB/s PCIe Gen4).
**Holds respected:** `op-ak-hold` (targeted A/Bs + correctness gates only), `autopilot-loop-hold`, `vidya-belief-quarantine` (0 belief tags), `dispatch-stack-lifecycle-program` (launch-only; boxes allowed), `rowprefix-v11-` (stale vs 2026-12-03 v11 promotion; not self-lifted; zero mutation of frozen v11). `rocm-kernel-authoring.md` is MISSING at `5c00afcea` and is never cited as an owner. `intake-3460` (SlowMist, HTTP 403) is `stage1-unverified`: **zero figures from it appear in this plan**.

## Subagent Fan-Out & Verification Audit

| Tier / Model | Count |
|---|---:|
| Claude `opus` | 7 |
| Claude `sonnet` | 18 |
| Claude `haiku` | 10 |
| Codex `gpt-6.1-sol` | 3 |
| Codex `gpt-6.1-terra` | 6 |
| Main thread (`Neon XHigh`) | 1 |
| **Total** | **44 workers + 1 main** |

- **Waves:** 4 Stage-2 waves completed (operator 4-wave cap honored; every post-Wave-4 surfaced source declined citing the cap).
- **Index yield:** 82 new sequential entries `intake-3431`..`intake-3512` (81 `dive-verified` + 1 HTTP-403 quarantined `intake-3460`) + 2 exact re-encounters (`intake-2725` NarrowSpec, `intake-3271` e-means). 0 validation errors on the new entries.
- **Anchor custody:** 510/510 anchors script-stamped (`validate_intake.py/check-anchors/v1`, `found: true`), 0 errors, 0 missing marks, 0 cross-paste overlap with `origin/main`.
- **Per-claim second-reader entailment (4 x haiku over 510 anchors):** **266 yes, 242 partial, 2 no** — both `no` rows surfaced, not auto-overturned: (1) `intake-3442` anchor 5 (Hatchery) defines the L0 hot cache only and does not prove hierarchy implementation/evaluation — the plan cites only verified DolphinBench/LongMemEval/CL-Bench results; (2) `intake-3470` anchor 5 (DSDE) Table 4 CNNDM row `178/234/180` places 234% under AdaEDL, not WVIR (WVIR 234% is GSM8K) — erratum recorded in `K4`, never cited as WVIR CNNDM.

## Key Grounding & Deep-Dive Corrections

1. **Qwen4-35B-A3B load path (`P1`-`P4`):** cherry-picking `llama.cpp#33626` alone CANNOT load ggml-org GGUFs — `epyc-llama@32a68f0` is 2,923 commits behind the #33626 base `45b8962` (1,358 diff lines in `qwen4exp.cpp`). Required order: `#33380` (3D `{k,1,hc_dim}` PLE conv + `TENSOR_ALLOW_RESHAPE`, keeping 2D Flash-Next GGUFs loadable) -> `#33626` (`case 40: 35B_A3B`, dense-FFN guard, `tokenizer_pre=="qwen4"`, `Qwen4-35B-A3B.jinja`) -> `#31185` (`--ple` split conversion) + upstream HIP-enabled `lightning-indexer` (upstream removed `!GGML_USE_HIP` and renamed `test_qsa_sparse_attn` -> `test_topk_qsa`).
2. **PLE size:** 21.8 GB (Q8_0/Q6_K) / 14.1 GB (Q4_K_M), NOT 11.5 GB — better for MI210: Q8_0 59.4 GB minus host-mmapped PLE 21.8 GB = 37.6 GB resident + 2.02 GB MTP (~39.6 GB), leaving ~24 GiB HBM spare (1M single-seq or np=4..8).
3. **ggml-org Q8_0 KLD 0.0359 is anomalously high** -> mandatory BF16 KLD audit in `P3` before any cutover (`P4`).
4. **SEC-ART-4 tokenizer/parser hazards (`intake-3472/3493/3505`, fixed in `P2`):** (a) unsanitized compat Jinja turns user `<think>`/`<|im_start|>`/`<tool_call>` into control IDs 248044..248319; (b) `encoding_qwen4.py` does not escape `</parameter>`/`</function>` in tool args; (c) schema-less `json.loads` turns string "75001" into int 75001; (d) text between tool calls is silently dropped; (e) bare `encode()` defaults to `allow_special=True`.
5. **RadixArk DFlash2 (`intake-3435`):** AL=4.354 is GB300 NVFP4 only (~9% above built-in MTP ceiling 4.0) and `dflash2.py` (`intake-3495`) ties draft width to the target `lm_head`, blocking zero-adapter NarrowSpec width folding. Measure built-in MTP first (`P3`); offline audit in `P5`; port gated in `M1`.
6. **e-means (`intake-3441` overturns two `intake-3271` claims):** `contrib/e_means` DOES ship spherical mode (`e_means_spherical.py`) and Triton/PyTorch/NumPy CPU backends (not CuTe-only), though orchestrator `faiss-cpu 1.13.2` lacks its C++ bindings and MI210 falls back to slow FP32 PyTorch.
7. **MiniMax-M4 / kernels:** our DS41/QSA indexers do not emit descending-score blocks, but moving just the top-1 block to position 0 suffices for the speculative online-softmax skip (`P6`); XPool's 3.44x assumes G≈C, while our G<<C box makes HiSparse GPU-as-Cache the right topology (`M2`); Dovetail FP8-MMA cannot run on MI210 (`K1`); SAW-INT4 is the plain-INT4 MI210 reference but warns of a 32.7 -> 14.7 tok/s per-request drop (`M3`).
8. **Agent memory:** `strategy_store.py` already has SQLite FTS5 + FAISS mirrors; Naive RAG won 6/7 settings with dense+reranker; BM25 alone 80.45% trails dense 86.17%; MEME shows all 6 memory systems fail Deletion/Cascade/Absence (3% Cascade, 2% Absence, BM25 0.27 Deletion) -> `P9` baseline before `M6` (Mem-inf 87.9% on matched LoCoMo, not 95.0%; EvoEmbedding 5.8x slower encode).
9. **Looped DS41 (`M5`, `K3`):** 75.8% -> 84.8% is 3/33 problems (McNemar p=0.25), with DeepInfra-vs-vLLM baseline confound and @300/@250 checkpoint cherry-picking; `dsv41-loop-eval` has 7 security hazards and is banned from execution.
10. **HarnessTax / RLVR (`P11`, `P12`):** a 2,000-token tool-output cap cut cost 14-26% with zero detectable success drop; single-seed pass@1 hides a 52 pp spread and 22/30 pass@64 regressions below base.

## Explicit Answers to Operator Questions

- **e-means (a) — project embedders & clustering:** BGE-large (1024d, legacy) and embeddinggemma2 (256d, `routing_classifier_manifest.yaml:L12-18`) stay **100% unchanged**. The concrete drop-in is standalone spherical `NumpyEmeans` replacing Euclidean `MiniBatchKMeans(seed=42, batch=256)` in `epyc-orchestrator:orchestration/repl_memory/routing_graph.py:L252-320 @ ab2f9aa` — zero speed win at k<=20; the only potential win is cosine-objective alignment with `IndexFlatIP`, tested offline in `P10`. IVF training pays off only above ~10^6-10^7 vectors.
- **e-means (b) — LLM token embeddings & PLE:** e-means **cannot replace learned LLM token-embedding layers** (trained end-to-end by LM loss; `e_means_quantized` only quantizes distance computations, not weights). At most it could train offline PQ/VQ codebooks compressing the 10M x 2048 Qwen4 PLE table (21.8 GB Q8_0; ~16x residency saving, not a decode speedup) behind a BF16 KLD gate and a new llama.cpp PQ gather op — dormant monitor `M4`.
- **Colleague's Strata `qwen4-opt` note (steering seq 2):** verified in `Strata@3c7556d8`. `route_and_plan_256x8` fused router+planner and `ffn_gate_inp_shexp` concat (QFUSE/Q8_INPLACE/LFUSE) are modest transferable wins, folded into `P6` (MI210) and `P7` (CPU). The 279.6/319.6 tok/s numbers are on an RTX 3090 and unreproducible here; the README draft-vocab pack claim was overturned by code audit; a reduced EN 40.5K draft vocab would need per-slice code/non-English acceptance gates (`K1`).
- **fa4-amd `@stablequan` follow-up:** retained as a **manual** operator follow-up in `P6` — if a fa4-amd lever is kept on MI210, Daniele shares the results with @stablequan; nothing is posted automatically.
- **SlowMist fake-Qwen GGUF (`intake-3460`):** HTTP 403 (Medium anti-bot wall), never bypassed, `stage1-unverified`, declined in `K3` with zero figures cited. Live defense: dive-verified `intake-3182` (MalSpark 'What is' chat-template vector) + `P2` (`gguf_security_gate.py` rules + SEC-ART-4 pin).
- **EV-33:** already done — bubblewrap isolation is `[x]` at `eval-tower-program.md:L382` (2026-12-03); no new box.
- **Qwen4 lineup swap — 14-file manifest (`P4`, prepared not applied):** `stack_templates/default.yaml:L91`; `orchestration/stack_topology.yaml:L80-81,L141`; `orchestration/launch_manifest.yaml:L72-76,L346`; `orchestration/model_registry.yaml`; `orchestration/model_descriptors.yaml`; `orchestration/derived/stack_priors.yaml`; `orchestration/routing_classifier_manifest.yaml:L24`; `orchestration/gpu_shadow_lane_np_ceiling.yaml`; `orchestration/gpu_shadow_lane_tenancy.yaml`; `orchestration/autopilot_speed_ceilings.yaml`; `orchestration/public_benchmarks.yaml`; `src/routing/role_model_composition.py:L47`; `src/routing/lrc1_routing_policy.py:L100,L108-112,L1605`; `src/routing/gpu_concurrency_admission.py:L328-405` (all `epyc-orchestrator@ab2f9aa`). Swap target is the live `Qwen3.6-35B-A3B-MTP-Q8_0` frontdoor `:8070` and aliases (no `qwen-3.8-35b-a3b` exists in the clones).

## Work packets

| Packet | Task or Posture | Owner | Class / Posture |
|---|---|---|---|
| P1 | **QWEN4-35B-SYNC-ORACLE-1** — Make Qwen4-35B-A3B ggml-org GGUFs loadable on an experimental epyc-llama branch by syncing llama.cpp #33380 -> #33626 -> #31185 plus the upstream HIP-enabled lightning-indexer, with a transformers reference-logit oracle, without touching frozen v11. | `handoffs/active/model-evaluation-queue.md` · `qwen-mtp-llamacpp-port` | `[non-inference]` |
| P2 | **SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1** — Close the five verified Qwen4 tokenizer/parser hazards and extend gguf_security_gate.py + SEC-ART-4 template pinning to the Qwen4 compat Jinja template before any Qwen4 GGUF is served. | `handoffs/active/stack-lifecycle-program.md` · `model-artifact-integrity` | `[non-inference]` |
| P3 | **QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1** — Measure Qwen4-35B-A3B Q8_0 on MI210 with host-mmapped PLE (21.8 GB) and on 4x24T CPU, audit the anomalous ggml-org Q8_0 KLD (0.0359) against BF16, and measure built-in MTP acceptance before any DFlash2 investment. | `handoffs/active/model-evaluation-queue.md` · `model-evaluation-queue` | `[inference]` |
| P4 | **QWEN4-35B-LINEUP-SWAP-PACKAGE-1** — Prepare (not apply) the 14-file Qwen3.6-35B-A3B-MTP-Q8_0 -> Qwen4-35B-A3B swap package for frontdoor :8070 and its aliases plus dashboards, gated on P3 evidence and P2 fixtures. | `handoffs/active/stack-lifecycle-program.md` · `model-stack-single-source-update-pipeline` | `[non-inference]` |
| P5 | **INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1** — Offline-audit the RadixArk Qwen4 DFlash2 drafter config for a GGUF port and fold budget/curve-aware depth-control lessons (CurveK, Nightjar, AdaEDL, DSDE, BASS, Budget-Decides-Drafter, HeadStart) into the existing SpecFit controller spec. | `handoffs/active/speculative-decoding.md` · `dflash2-block-drafter-experimental-build` | `[non-inference]` |
| P6 | **MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1** — Port fa4-amd CU-aware split-KV decode + AOT cache validation and MiniMax-M4 speculative online-softmax skip (top-1 block moved to position 0) to gfx90a wave64, folding transferable Strata route_and_plan / shexp-concat ideas. | `handoffs/active/autokernel-akx-program.md` · `autokernel-all-devices-all-dimensions` | `[non-inference]` |
| P7 | **CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1** — Test paged-kv #70's x86 long-context FA recovery (software prefetch + head-major KV layout) on Zen 5 CPU flash-attention, plus the CPU half of the Strata shexp-gate concat. | `handoffs/active/cpu-decode-roofline-program.md` · `cpu-decode-roofline-program` | `[non-inference]` |
| P8 | **AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1** — Adopt TensorLean bounds/boundary-condition and TensorRace data-race lessons as cheap AK correctness canaries (edge shapes, tail tiles, LDS race probes) without adopting the formal toolchains. | `handoffs/active/autokernel-akx-program.md` · `autokernel-cross-workload-keep-gate` | `[non-inference]` |
| P9 | **MEMRL-RAW-LOG-HYBRID-FTS5-AND-MEME-EVAL-1** — Establish a hybrid FTS5 + dense + reranker raw-log retrieval baseline with explicit tombstone/dependency rows and a patched local agent-memory-benchmarks + MEME runner before any Mem-inf / EvoEmbedding investment. | `handoffs/active/memory-program.md` · `repl-session-memory-maturity` | `[non-inference]` |
| P10 | **ROUTING-EMEANS-SPHERICAL-AB-1** — Offline A/B of standalone spherical NumpyEmeans vs Euclidean MiniBatchKMeans(seed=42, batch=256) in routing_graph.py, keeping BGE-large and embeddinggemma2 embedders unchanged. | `handoffs/active/routing-program.md` · `routing-program` | `[non-inference]` |
| P11 | **HARNESS-COST-LEDGER-AND-TOOLCAP-AB-1** — Add a per-task harness cost ledger and A/B a 2,000-token tool-output cap on our coding-agent harness. | `handoffs/active/context-and-token-economy.md` · `tool-output-compression` | `[non-inference]` |
| P12 | **EV-RLVR-MULTISEED-AND-BEHAVIOR-TAXONOMY-1** — Require multi-seed pass@k reporting and a behavior taxonomy for coding-agent evals in the eval tower. | `handoffs/active/eval-tower-program.md` · `scoring-infra-standardization` | `[non-inference]` |
| M1 | DFlash2 GGUF port, DSpine2 / SpecForge drafter training and GTO / LK-loss / VSD draft-training methods | `handoffs/active/speculative-decoding.md` | `monitor` (no checkbox) |
| M2 | HiSparse GPU-as-Cache hierarchical sparse KV, XPool, UlaCache, JigSLO and GPU multitasking | `handoffs/active/kv-cache-program.md` | `monitor` (no checkbox) |
| M3 | SAW-INT4 plain-INT4 KV cache as the MI210 low-bit KV reference | `handoffs/active/quantization-and-low-bit.md` | `monitor` (no checkbox) |
| M4 | e-means-trained PQ/VQ codebooks compressing the Qwen4 PLE table | `handoffs/active/quantization-and-low-bit.md` | `monitor` (no checkbox) |
| M5 | Looped DeepSeek-V4.1 recurrent checkpoints and EXL3/STQ/MXFP4 loop trainer | `handoffs/active/deepseek-v41-flash-evaluation.md` | `monitor` (no checkbox) |
| M6 | Mem-inf test-time evolving memory embeddings, EvoEmbedding and LMEB | `handoffs/active/memory-program.md` | `monitor` (no checkbox) |
| K1 | Declined: Dovetail FP8-MMA FP4 KV on MI210 and unreproducible Strata throughput / draft-vocab claims | `handoffs/active/autokernel-akx-program.md` | `knowledge-only` (no checkbox) |
| K2 | Superseded: filesystem-memory benchmark, Factory Router and TrueMemory | `handoffs/active/routing-program.md` | `knowledge-only` (no checkbox) |
| K3 | Security quarantine: dsv41-loop-eval kit banned; SlowMist fake-Qwen report unverified | `handoffs/active/stack-lifecycle-program.md` | `knowledge-only` (no checkbox) |
| K4 | Closed threads and errata: DSDE Table 4 CNNDM attribution and Hatchery hierarchy claim | `handoffs/active/speculative-decoding.md` | `knowledge-only` (no checkbox) |

### Safe concurrency & execution sequence
- **Immediate non-inference wave (spare cores, no benchmark contention):** `P1`, `P2`, `P5`, `P7`, `P8`, `P9`, `P10`, `P11`, `P12` in parallel; `P6` kernel authoring in parallel (timed MI210 A/Bs only as targeted A/Bs under `op-ak-hold`).
- **Gated inference:** `P3` after `P1` + `P2` (S1 MI210 slot + S2 CPU slot, same-era preflight).
- **Gated package:** `P4` after `P3` + `P2`; apply/launch needs the operator (`dispatch-stack-lifecycle-program`).

## Detailed immediate work packets (`P1`-`P12`)

### P1 — QWEN4-35B-SYNC-ORACLE-1 (`handoffs/active/model-evaluation-queue.md` · `## Track: qwen-mtp-llamacpp-port`)

- **Project decision:** Make Qwen4-35B-A3B ggml-org GGUFs loadable on an experimental epyc-llama branch by syncing llama.cpp #33380 -> #33626 -> #31185 plus the upstream HIP-enabled lightning-indexer, with a transformers reference-logit oracle, without touching frozen v11.
- **Covered sources & ledger:** intake-3431, intake-3433, intake-3471, intake-3473, intake-3474, intake-3492, intake-3503, intake-3504 (`L01`).
- **Pinned implementation gap:** epyc-llama@32a68f0 src/models/qwen4exp.cpp:L107 (only case 48), L159 (unguarded n_expert_used divide), L211 (2D {k,hc_dim} PLE conv), L1270-1271 (MoE-only assert); src/llama-vocab.cpp:L2218 (no 'qwen4' pre-tokenizer alias); ggml/src/ggml-cuda/lightning-indexer.cu:L6-237,L468-488 (!GGML_USE_HIP fallback); tests/test-backend-ops.cpp:L10596-10601 (test_qsa_sparse_attn). — Cherry-picking #33626 alone cannot load ggml-org Qwen4 GGUFs: epyc-llama@32a68f0 is 2,923 commits behind the #33626 base 45b8962 (1,358 diff lines in qwen4exp.cpp); the 3D {k,1,hc_dim} PLE conv + TENSOR_ALLOW_RESHAPE (#33380), case 40 35B_A3B + dense-FFN guard + tokenizer_pre=='qwen4' + Qwen4-35B-A3B.jinja (#33626) and --ple split conversion (#31185) are all missing, and lightning-indexer is still HIP-gated (upstream removed !GGML_USE_HIP and renamed test_qsa_sparse_attn -> test_topk_qsa).
- **Operational change & benefit:** Ordered sync #33380 -> #33626 -> #31185 + upstream HIP lightning-indexer on an experimental branch off production-consolidated-v11, retaining 2D Flash-Next GGUF loadability, plus a transformers modeling_qwen4_exp.py / masking_utils.py reference-logit oracle on fixed prompts. (Unblocks every downstream Qwen4 packet (P3/P4/P5) with a load-and-logit-correct build while keeping existing Qwen3.8-Flash-Next 2D-PLE GGUFs loadable.)
- **Execution & hold conditions:** Offline non-inference build + CPU unit/oracle tests on S3/S2 spare cores; experimental branch only, zero frozen v11 mutation.
- **Six-control rigor / conformance:** (1) old 2D Flash-Next GGUF still loads and matches pre-sync logits bit-exactly; (2) ggml-org Qwen4 Q8_0 GGUF loads with case 40 35B_A3B; (3) first-N-token logits vs transformers reference within declared tolerance on fixed prompts; (4) tokenizer_pre=='qwen4' token-ID parity vs tokenization_qwen4.py; (5) test_topk_qsa passes on CPU and build-hip; (6) div-by-zero guard and dense-FFN path unit tests.
- **Sufficiency / stop rule:** Done when the oracle passes on CPU and HIP builds; if the 2D Flash-Next regression fails, stop and keep the sync out of any promotion branch. Broader trigger: none (foundational correctness).

```text
- [ ] **QWEN4-35B-SYNC-ORACLE-1** [non-inference] Sync the Qwen4-35B-A3B load path onto an experimental epyc-llama branch off `production-consolidated-v11@32a68f0` in strict order `llama.cpp#33380` (3D `{k,1,hc_dim}` PLE conv + `TENSOR_ALLOW_RESHAPE`, keeping 2D Flash-Next GGUFs loadable) -> `#33626` (`case 40: 35B_A3B` at `qwen4exp.cpp:L107`, dense-FFN guard vs `L1270-1271`, `max(n_expert_used,1)` at `L159`, `tokenizer_pre=="qwen4"` alias at `llama-vocab.cpp:L2218`, `Qwen4-35B-A3B.jinja`) -> `#31185` (`--ple` split conversion) + upstream HIP-enabled `lightning-indexer` (drop `!GGML_USE_HIP`, `test_qsa_sparse_attn` -> `test_topk_qsa`), with a transformers reference-logit oracle (`intake-3471`, `intake-3492`, `intake-3503`, `intake-3504`).
      · done when: ggml-org Qwen4-35B-A3B Q8_0 GGUF loads on CPU and build-hip, first-N-token logits match the transformers reference within declared tolerance on fixed prompts, test_topk_qsa passes, and a pre-sync 2D Flash-Next GGUF still loads with identical logits (zero frozen v11 mutation).
      · gate: none        · inputs: `handoffs/active/model-evaluation-queue.md`
```
- **Brief:** `--where epyc-llama:src/models/qwen4exp.cpp, epyc-llama:src/llama-vocab.cpp, epyc-llama:ggml/src/ggml-cuda/lightning-indexer.cu, epyc-llama:tests/test-backend-ops.cpp, epyc-llama:conversion/` · `--approach` "Rebase-sync #33380 then #33626 then #31185 plus upstream HIP lightning-indexer onto an experimental branch; keep the 2D PLE conv loader path; add a transformers modeling_qwen4_exp.py reference-logit oracle and a 2D Flash-Next regression fixture." · `--acceptance` "Verified: ggml-org Qwen4-35B-A3B Q8_0 GGUF loads on CPU and build-hip, first-N-token logits match the transformers reference within declared tolerance on fixed prompts, test_topk_qsa passes, and a pre-sync 2D Flash-Next GGUF still loads with identical logits (zero frozen v11 mutation)."

### P2 — SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1 (`handoffs/active/stack-lifecycle-program.md` · `## Track: model-artifact-integrity`)

- **Project decision:** Close the five verified Qwen4 tokenizer/parser hazards and extend gguf_security_gate.py + SEC-ART-4 template pinning to the Qwen4 compat Jinja template before any Qwen4 GGUF is served.
- **Covered sources & ledger:** intake-3472, intake-3493, intake-3505 (`L02`).
- **Pinned implementation gap:** epyc-root@5c00afcea scripts/utils/gguf_security_gate.py:L81-82 (gate 1.0.0, receipt gguf-security-scan-receipt/1), L2791 (template analysis), L3493 (verdict), L4232-4233 (--require-base fail-closed); handoffs/active/stack-lifecycle-program.md:L175 (SEC-ART-4 open). — Qwen4 encoding_qwen4.py / tokenization_qwen4.py (intake-3472/3493/3505) show: (a) the unsanitized compat Jinja template turns user-typed <think>/<|im_start|>/<tool_call> into control IDs 248044..248319; (b) </parameter> and </function> inside tool args are not escaped; (c) schema-less json.loads turns string "75001" into int 75001; (d) text between tool calls is silently dropped; (e) bare encode() defaults to allow_special=True. SEC-ART-4 served-template pins remain open at stack-lifecycle-program.md:L175.
- **Operational change & benefit:** Add a Qwen4 token/parser conformance suite and gguf_security_gate.py template rules (control-token injection, unescaped tool-arg closers, schema-typed argument parsing, inter-call text retention, allow_special=False default) and bind the Qwen4 template SHA into the SEC-ART-4 served_template_sha256 pin. (Prevents user-text control-token injection, tool-call argument smuggling and silent type/text corruption on the new frontdoor model; also closes the 'What is' chat-template vector verified in intake-3182.)
- **Execution & hold conditions:** Offline non-inference scanner/unit-test work; stack-lifecycle-program is launch-only frozen (dispatch-stack-lifecycle-program hold) but boxes are allowed.
- **Six-control rigor / conformance:** (1) user-text <think>/<|im_start|>/<tool_call> encodes as plain text (zero IDs in 248044..248319); (2) </parameter> / </function> inside args round-trip escaped; (3) schema-typed string "75001" stays string; (4) inter-call text preserved; (5) encode() default allow_special=False; (6) one-byte-modified template copy refused by the SEC-ART-4 pin.
- **Sufficiency / stop rule:** Done when all six fixtures pass and gguf_security_gate.py flags the unsanitized compat template; any failing fixture blocks P4 cutover. Broader trigger: none.

```text
- [ ] **SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1** [non-inference] Extend `scripts/utils/gguf_security_gate.py` (template analysis `L2791`, verdict `L3493`, `--require-base` `L4232-4233`) and the open `SEC-ART-4` served-template pin (`stack-lifecycle-program.md:L175`) to Qwen4-35B-A3B: add conformance fixtures proving (a) user-typed `<think>`/`<|im_start|>`/`<tool_call>` never become control IDs `248044..248319`, (b) `</parameter>`/`</function>` inside tool args are escaped, (c) schema-typed args keep string `"75001"` a string, (d) text between tool calls is retained, and (e) `encode()` defaults to `allow_special=False` (`intake-3472`, `intake-3493`, `intake-3505`); pin the sanitized Qwen4 template SHA.
      · done when: Six Qwen4 tokenizer/parser/template fixtures pass, gguf_security_gate.py flags the unsanitized compat template with a failing verdict, and a one-byte-modified Qwen4 template copy is refused by the SEC-ART-4 pin test.
      · gate: none        · inputs: `handoffs/active/stack-lifecycle-program.md` `scripts/utils/gguf_security_gate.py`
```
- **Brief:** `--where epyc-root:scripts/utils/gguf_security_gate.py, epyc-root:tests/, epyc-orchestrator:src/ (tool-call parser)` · `--approach` "Port the five hazards from encoding_qwen4.py/tokenization_qwen4.py into deterministic fixtures, add template-rule detectors to gguf_security_gate.py, and wire the sanitized template SHA into the SEC-ART-4 pin with a one-byte-mutation refusal test." · `--acceptance` "Verified: Six Qwen4 tokenizer/parser/template fixtures pass, gguf_security_gate.py flags the unsanitized compat template with a failing verdict, and a one-byte-modified Qwen4 template copy is refused by the SEC-ART-4 pin test."

### P3 — QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 (`handoffs/active/model-evaluation-queue.md` · `## Track: model-evaluation-queue`)

- **Project decision:** Measure Qwen4-35B-A3B Q8_0 on MI210 with host-mmapped PLE (21.8 GB) and on 4x24T CPU, audit the anomalous ggml-org Q8_0 KLD (0.0359) against BF16, and measure built-in MTP acceptance before any DFlash2 investment.
- **Covered sources & ledger:** intake-3432, intake-3434 (`L03`).
- **Pinned implementation gap:** epyc-orchestrator@ab2f9aa src/routing/gpu_concurrency_admission.py:L328-405 (frontdoor_mi210_vram Qwen3.6-35B-A3B-MTP-Q8_0 baselines); epyc-llama@32a68f0 common/speculative.cpp:L46 (draft-mtp), src/models/qwen4exp.cpp:L120,L455-457 (MTP head). — No same-era Qwen4 numbers exist on our hardware; PLE is 21.8 GB (Q8_0/Q6_K) / 14.1 GB (Q4_K_M), not 11.5 GB, so Q8_0 59.4 GB minus host-mmapped PLE = 37.6 GB resident + 2.02 GB MTP (~39.6 GB) leaves ~24 GiB HBM spare; ggml-org's own Q8_0 KLD 0.0359 is anomalously high and unaudited.
- **Operational change & benefit:** Bounded bring-up on the P1 build: MI210 Q8_0 with --ple host mmap at np=1/4/8 and d1k/d32k, CPU 4x24T Q8_0 then Q4_K_M, BF16-reference KLD on a fixed corpus, and built-in MTP acceptance (AL) per depth. (Produces the evidence P4 needs for a lineup swap and decides whether the ~24 GiB spare HBM buys 1M single-seq or np=4..8 concurrency; prevents shipping a mis-quantized Q8_0.)
- **Execution & hold conditions:** Inference packet: S1 MI210 slot + S2 CPU slot, same-era preflight_membw.sh; gated on P1 build and P2 fixtures; no production lineup change.
- **Six-control rigor / conformance:** (1) BF16 reference KLD with A/A floor; (2) same-era baseline vs Qwen3.6-35B-A3B-MTP-Q8_0 at matched np/ctx; (3) every tok/s states threads/np/ctx/metric/workload; (4) HBM residency audit via rocm-smi (37.6 + 2.02 GB expected); (5) MTP AL per depth with n>=200 rounds; (6) futility look at N/2 for each arm.
- **Sufficiency / stop rule:** Stop the Q8_0 arm if BF16 KLD exceeds the A/A-floor gate (requantize locally from BF16 instead); stop the CPU Q4_K_M arm at N/2 if flat vs Q8_0. Broader trigger: M1 DFlash2 port opens only if built-in MTP AL leaves material headroom.

```text
- [ ] **QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1** [inference] Bring up Qwen4-35B-A3B on the `QWEN4-35B-SYNC-ORACLE-1` build: MI210 `Q8_0` (59.4 GB) with host-mmapped PLE (21.8 GB, not 11.5 GB) for ~37.6 GB resident + 2.02 GB MTP (~24 GiB HBM spare) at np=1/4/8 and d1k/d32k, CPU 4x24T `Q8_0` then `Q4_K_M` (PLE 14.1 GB), a BF16-reference KLD audit of the anomalous ggml-org `Q8_0` KLD `0.0359` (`intake-3434`), and built-in MTP acceptance per depth before any DFlash2 work (`intake-3432`), against same-era Qwen3.6-35B-A3B-MTP-Q8_0 baselines.
      · done when: Signed bring-up JSON records MI210 and CPU tok/s with full shape (threads/np/ctx/metric/workload), HBM residency, built-in MTP acceptance per depth, and a BF16 KLD verdict vs A/A floor for Q8_0 (and Q4_K_M), each with a stop-on-futility look.
      · gate: QWEN4-35B-SYNC-ORACLE-1, SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1        · inputs: `handoffs/active/model-evaluation-queue.md`
```
- **Brief:** `--where epyc-llama:experimental qwen4 branch, epyc-inference-research:configs/np_ctx_depth_matrix/argv_a3b_gpu.json, epyc-inference-research:configs/np_ctx_depth_matrix/argv_a3b_cpu.json` · `--approach` "Clone the a3b GPU/CPU matrix argv for Qwen4 with --ple host mmap; run BF16-reference KLD first, then np/ctx sweeps and MTP depth sweep under same-era preflight; record every number with its shape." · `--acceptance` "Verified: Signed bring-up JSON records MI210 and CPU tok/s with full shape (threads/np/ctx/metric/workload), HBM residency, built-in MTP acceptance per depth, and a BF16 KLD verdict vs A/A floor for Q8_0 (and Q4_K_M), each with a stop-on-futility look."

### P4 — QWEN4-35B-LINEUP-SWAP-PACKAGE-1 (`handoffs/active/stack-lifecycle-program.md` · `## Track: model-stack-single-source-update-pipeline`)

- **Project decision:** Prepare (not apply) the 14-file Qwen3.6-35B-A3B-MTP-Q8_0 -> Qwen4-35B-A3B swap package for frontdoor :8070 and its aliases plus dashboards, gated on P3 evidence and P2 fixtures.
- **Covered sources & ledger:** intake-3432, intake-3434 (`L04`).
- **Pinned implementation gap:** epyc-orchestrator@ab2f9aa stack_templates/default.yaml:L91; orchestration/stack_topology.yaml:L80-81,L141; orchestration/launch_manifest.yaml:L72-76,L346; orchestration/routing_classifier_manifest.yaml:L24; src/routing/role_model_composition.py:L47; src/routing/lrc1_routing_policy.py:L100,L108-112,L1605; src/routing/gpu_concurrency_admission.py:L328-405. — Operator steering (seq 1) names the live 35B-A3B slot Qwen3.6-35B-A3B-MTP-Q8_0 (frontdoor CPU :8070 plus worker_general/worker_math/toolrunner/worker_explore aliases) as the swap target; the model id is hard-coded across 14 orchestrator files (default.yaml, stack_topology.yaml, launch_manifest.yaml, model_registry.yaml, model_descriptors.yaml, derived/stack_priors.yaml, routing_classifier_manifest.yaml, gpu_shadow_lane_np_ceiling.yaml, gpu_shadow_lane_tenancy.yaml, autopilot_speed_ceilings.yaml, public_benchmarks.yaml, role_model_composition.py, lrc1_routing_policy.py, gpu_concurrency_admission.py).
- **Operational change & benefit:** Single-source swap package via the stack lifecycle pipeline: one diff per file, new model id/artifact path/template SHA, measured ceilings from P3 replacing Qwen3.6 numbers, dashboards re-pointed, and a rollback package. (Makes the operator's top-priority lineup swap a one-step reviewed apply once P3 passes, with no stale Qwen3.6 numbers left in admission or ceilings.)
- **Execution & hold conditions:** Non-inference package authoring only; dispatch-stack-lifecycle-program hold means apply/launch requires operator; gated on P3 and P2.
- **Six-control rigor / conformance:** (1) grep proves zero residual qwen3.6-35b-a3b-mtp-q8_0 in the 14 files after dry-run apply; (2) registry/schema validators pass; (3) admission ceilings cite P3 artifacts only; (4) template SHA equals P2 pin; (5) rollback package restores byte-identical files; (6) stack reload dry-run checks CPU bench path.
- **Sufficiency / stop rule:** Package is ready when all six checks pass in dry-run; if P3 KLD or tok/s fails its gate, the package is shelved and Qwen3.6 stays. Broader trigger: none.

```text
- [ ] **QWEN4-35B-LINEUP-SWAP-PACKAGE-1** [non-inference] Author (do not apply) the Qwen3.6-35B-A3B-MTP-Q8_0 -> Qwen4-35B-A3B lineup swap package for frontdoor `:8070` and its aliases across the 14 orchestrator files (`stack_templates/default.yaml:L91`, `stack_topology.yaml:L80-81`, `launch_manifest.yaml:L72-76,L346`, `model_registry.yaml`, `model_descriptors.yaml`, `derived/stack_priors.yaml`, `routing_classifier_manifest.yaml:L24`, `gpu_shadow_lane_np_ceiling.yaml`, `gpu_shadow_lane_tenancy.yaml`, `autopilot_speed_ceilings.yaml`, `public_benchmarks.yaml`, `role_model_composition.py:L47`, `lrc1_routing_policy.py:L108-112`, `gpu_concurrency_admission.py:L328-405`) plus dashboards, using only `QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1` measurements and the `SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1` template SHA, with a byte-identical rollback package.
      · done when: Dry-run apply leaves zero qwen3.6-35b-a3b-mtp-q8_0 references in the 14 files, registry validators pass, ceilings cite only P3 artifacts, the template SHA matches the P2 pin, and the rollback package restores byte-identical files.
      · gate: QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1, SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1        · inputs: `handoffs/active/stack-lifecycle-program.md`
```
- **Brief:** `--where epyc-orchestrator:stack_templates/default.yaml, epyc-orchestrator:orchestration/, epyc-orchestrator:src/routing/` · `--approach` "Generate the 14-file diff from one model-id/artifact/template-SHA source, substitute P3-measured ceilings, re-point dashboards, and emit a rollback package; validate by dry-run apply plus grep and registry validators." · `--acceptance` "Verified: Dry-run apply leaves zero qwen3.6-35b-a3b-mtp-q8_0 references in the 14 files, registry validators pass, ceilings cite only P3 artifacts, the template SHA matches the P2 pin, and the rollback package restores byte-identical files."

### P5 — INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1 (`handoffs/active/speculative-decoding.md` · `## Track: dflash2-block-drafter-experimental-build`)

- **Project decision:** Offline-audit the RadixArk Qwen4 DFlash2 drafter config for a GGUF port and fold budget/curve-aware depth-control lessons (CurveK, Nightjar, AdaEDL, DSDE, BASS, Budget-Decides-Drafter, HeadStart) into the existing SpecFit controller spec.
- **Covered sources & ledger:** intake-3435, intake-3454, intake-3455, intake-3456, intake-3463, intake-3465, intake-3466, intake-3470, intake-3482, intake-3484, intake-3485, intake-3495, intake-3499, intake-2725 (`L05`).
- **Pinned implementation gap:** epyc-llama@32a68f0 common/speculative.cpp:L42-53 (mtp/dflash/dspark/tree types), L1360 (DFlash2), L1381-1385 (SpecFit); SpecForge dflash2.py (intake-3495, draft width tied to target lm_head). — RadixArk/Qwen4-35B-A3B-Dflash2 AL=4.354 is measured on GB300 NVFP4 only (~9% above the built-in MTP ceiling 4.0) and dflash2.py ties draft width to the target lm_head, blocking zero-adapter NarrowSpec (intake-2725) width folding; our SpecFit controller lacks batch-throughput-curve and early-exit inputs.
- **Operational change & benefit:** Config/weight-layout audit of the RadixArk drafter vs our DFlash2 loader (no port yet) + SpecFit controller spec extended with throughput-curve (CurveK), adaptive draft-length (Nightjar/AdaEDL/DSDE KLD stability) and batch-size (BASS, Synergy) inputs, all offline. (Decides whether a DFlash2 GGUF port is worth M1 investment once P3 measures built-in MTP, and gives SpecFit a cost-curve-aware depth policy for np>1.)
- **Execution & hold conditions:** Offline non-inference audit and controller simulation over retained traces; no runtime change.
- **Six-control rigor / conformance:** (1) tensor-layout diff of RadixArk drafter vs our DFlash2 loader; (2) lm_head-tied width check vs NarrowSpec; (3) controller simulation on held-out traces; (4) renewal-rate metric, not acceptance alone; (5) DSDE Table 4 CNNDM erratum respected (234% belongs to AdaEDL); (6) zero extra per-step syncs.
- **Sufficiency / stop rule:** Close the DFlash2 port path if the audit shows incompatible layout or P3 built-in MTP AL is within ~9% of 4.354; keep only the controller spec. Broader trigger: M1 opens on a loader-compatible drafter plus headroom.

```text
- [ ] **INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1** [non-inference] Offline-audit `RadixArk/Qwen4-35B-A3B-Dflash2` (`intake-3435`; AL `4.354` is GB300 NVFP4 only, ~9% above built-in MTP ceiling `4.0`) against our DFlash2 loader (`common/speculative.cpp:L1360`) and SpecForge `dflash2.py` lm_head-tied width (`intake-3495`, blocking NarrowSpec `intake-2725` width folding), and extend the SpecFit controller spec (`L1381-1385`) with throughput-curve, adaptive draft-length and batch-size inputs from CurveK (`intake-3456`, `intake-3482`), Nightjar (`intake-3466`), AdaEDL (`intake-3485`), DSDE (`intake-3470`), BASS (`intake-3484`), `intake-3499`, `intake-3454`, `intake-3455`, `intake-3463`, `intake-3465`.
      · done when: Audit report states DFlash2 drafter layout compatibility and a GO/NO-GO for a GGUF port conditioned on P3 built-in MTP AL, and an offline controller simulation reports held-out renewal-rate regret vs static SpecFit for the curve/early-exit/batch-aware policy.
      · gate: none        · inputs: `handoffs/active/speculative-decoding.md`
```
- **Brief:** `--where epyc-llama:common/speculative.cpp, epyc-inference-research:scripts/benchmark/` · `--approach` "Diff the RadixArk config and tensor names against our DFlash2 loader, check lm_head-tied width, then simulate curve/early-exit/batch-aware depth policies on retained traces under renewal-rate scoring." · `--acceptance` "Verified: Audit report states DFlash2 drafter layout compatibility and a GO/NO-GO for a GGUF port conditioned on P3 built-in MTP AL, and an offline controller simulation reports held-out renewal-rate regret vs static SpecFit for the curve/early-exit/batch-aware policy."

### P6 — MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1 (`handoffs/active/autokernel-akx-program.md` · `## Track: autokernel-all-devices-all-dimensions`)

- **Project decision:** Port fa4-amd CU-aware split-KV decode + AOT cache validation and MiniMax-M4 speculative online-softmax skip (top-1 block moved to position 0) to gfx90a wave64, folding transferable Strata route_and_plan / shexp-concat ideas.
- **Covered sources & ledger:** intake-3436, intake-3437, intake-3438, intake-3450, intake-3461, intake-3475 (`L06`).
- **Pinned implementation gap:** epyc-llama@32a68f0 ggml/src/ggml-cuda/fattn.cu:L676,L1180,L1761 (QSA src5/src6); ggml/src/ggml-hip/CMakeLists.txt:L92; src/models/qwen4exp.cpp:L685-689 (QSA); Strata@3c7556d8 route_and_plan_256x8. — Our DS41/QSA indexers do not emit descending-score blocks, but MiniMax-M4's speculative online softmax skip only needs the top-1 block at position 0; fa4-amd CU-aware split-KV decode + AOT cache validation exist for AMD but are untested on gfx90a wave64; Strata route_and_plan_256x8 fused router+planner and ffn_gate_inp_shexp concat (QFUSE/Q8_INPLACE/LFUSE) are CUDA-only.
- **Operational change & benefit:** gfx90a split-KV decode with CU-aware split selection and AOT cache validation, top-1-first block reorder enabling online-softmax skip in the QSA path, and a HIP fused 256x8 router+planner / shexp-gate concat prototype, each under AK op-correctness gates. (Targets long-context decode attention and MoE routing overhead on MI210 for Qwen4 and DS41 without lossy changes.)
- **Execution & hold conditions:** Non-inference kernel authoring + op-correctness unit tests; timed MI210 A/Bs are targeted A/Bs permitted under op-ak-hold; no daemon relaunch.
- **Six-control rigor / conformance:** (1) test-backend-ops bit/ULP parity vs reference FA; (2) top-1-first reorder exactness (no skipped mass beyond bound); (3) split-KV determinism across splits; (4) AOT cache invalidation on arch/shape change; (5) fused router top-k equality vs unfused; (6) >=2% isolated / >=5% E2E keep rule with A/A floor.
- **Sufficiency / stop rule:** Drop any sub-lever that misses the keep rule at N/2; if kept, Daniele shares MI210 results with @stablequan manually (operator follow-up, not automated). Broader trigger: none.

```text
- [ ] **MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1** [non-inference] Port to gfx90a wave64 (`fattn.cu:L676,L1180,L1761`, `ggml-hip/CMakeLists.txt:L92`): (1) `fa4-amd` CU-aware split-KV decode + AOT cache validation (`intake-3438`); (2) MiniMax-M4 speculative online-softmax skip by moving only the top-1 QSA block to position 0 (`intake-3437`, `intake-3461`, `intake-3475`; our indexers do not emit descending-score blocks); (3) a HIP prototype of Strata `route_and_plan_256x8` fused router+planner and `ffn_gate_inp_shexp` concat (`intake-3436`); and (4) SiblingAttention prefill-decode overlap notes (`intake-3450`), each behind test-backend-ops parity and the AK keep rule.
      · done when: Each sub-lever has test-backend-ops parity on gfx90a and a same-era targeted MI210 A/B verdict under the >=2% isolated / >=5% E2E keep rule (with A/A floor); kept levers are recorded for a manual @stablequan share-out by the operator.
      · gate: none        · inputs: `handoffs/active/autokernel-akx-program.md`
```
- **Brief:** `--where epyc-llama:ggml/src/ggml-cuda/fattn.cu, epyc-llama:ggml/src/ggml-cuda/qsa-sparse.cu, epyc-llama:ggml/src/ggml-cuda/topk-moe.cu, epyc-llama:ggml/src/ggml-hip/CMakeLists.txt` · `--approach` "Implement split-KV with CU-count-aware split choice and AOT cache keying, add top-1-first block reorder in the QSA path, prototype a fused 256x8 router+planner in HIP, and gate every lever on test-backend-ops parity plus a targeted MI210 A/B." · `--acceptance` "Verified: Each sub-lever has test-backend-ops parity on gfx90a and a same-era targeted MI210 A/B verdict under the >=2% isolated / >=5% E2E keep rule (with A/A floor); kept levers are recorded for a manual @stablequan share-out by the operator."

### P7 — CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1 (`handoffs/active/cpu-decode-roofline-program.md` · `## Track: cpu-decode-roofline-program`)

- **Project decision:** Test paged-kv #70's x86 long-context FA recovery (software prefetch + head-major KV layout) on Zen 5 CPU flash-attention, plus the CPU half of the Strata shexp-gate concat.
- **Covered sources & ledger:** intake-3449 (`L07`).
- **Pinned implementation gap:** epyc-llama@32a68f0 ggml/src/ggml-cpu/ops.cpp:L11603 (one_chunk FA), L12111 (tiled FA), L12651-12672 (sparse top-k), L15918-16022 (GDN chunked + replay). — No paged KV path exists in our CPU FA (ops.cpp:L11603/L12111); paged-kv #70 (intake-3449) recovers x86 long-context FA cost via prefetch + head-major layout but is unmeasured on AVX-512 Zen 5 NPS4.
- **Operational change & benefit:** Microbench prefetch distance and head-major KV layout in the tiled CPU FA path at d32k/d64k on 24T/48T/96T, plus fused shexp-gate concat in the CPU MoE gate. (Targets CPU long-context decode attention cost for Qwen4 / Qwen3.6 frontdoor on DDR5-5600 without changing numerics.)
- **Execution & hold conditions:** Non-inference code + isolated microbench on S2 spare cores with preflight_membw.sh; E2E only on an S2 CPU slot.
- **Six-control rigor / conformance:** (1) bit-exact FA output vs current path; (2) same-era preflight; (3) 24T/48T/96T shape stated; (4) d32k and d64k separately; (5) NUMA maps checked; (6) >=2% isolated / >=5% E2E keep rule.
- **Sufficiency / stop rule:** Close if neither prefetch nor head-major clears 2% isolated at d32k by N/2. Broader trigger: none.

```text
- [ ] **CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1** [non-inference] Microbench `paged-kv #70` x86 long-context FA recovery (`intake-3449`: software prefetch + head-major KV layout) in the CPU flash-attention paths (`ops.cpp:L11603` one_chunk, `L12111` tiled, `L12651-12672` sparse top-k) on Zen 5 at d32k/d64k and 24T/48T/96T, plus the CPU half of the Strata `ffn_gate_inp_shexp` gate concat, keeping bit-exact outputs.
      · done when: Microbench report with bit-exact parity gives per-shape (threads/ctx) isolated FA deltas for prefetch and head-major layout, and a keep/close verdict under the >=2% isolated / >=5% E2E rule.
      · gate: none        · inputs: `handoffs/active/cpu-decode-roofline-program.md`
```
- **Brief:** `--where epyc-llama:ggml/src/ggml-cpu/ops.cpp` · `--approach` "Add a prefetch-distance knob and an optional head-major KV layout to the tiled FA path, verify bit-exactness, then sweep threads and context on isolated cores with same-era preflight." · `--acceptance` "Verified: Microbench report with bit-exact parity gives per-shape (threads/ctx) isolated FA deltas for prefetch and head-major layout, and a keep/close verdict under the >=2% isolated / >=5% E2E rule."

### P8 — AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (`handoffs/active/autokernel-akx-program.md` · `## Track: autokernel-cross-workload-keep-gate`)

- **Project decision:** Adopt TensorLean bounds/boundary-condition and TensorRace data-race lessons as cheap AK correctness canaries (edge shapes, tail tiles, LDS race probes) without adopting the formal toolchains.
- **Covered sources & ledger:** intake-3453, intake-3462 (`L08`).
- **Pinned implementation gap:** epyc-llama@32a68f0 tests/test-backend-ops.cpp:L10596-10601; handoffs/active/autokernel-akx-program.md:L25 (cross-workload keep gate track). — AK op-correctness runs mostly nominal shapes; TensorLean (intake-3453) and TensorRace (intake-3462) show production GPU kernels fail at boundary shapes and on LDS/shared-memory races that nominal tests miss.
- **Operational change & benefit:** Add boundary-shape (tail tiles, ne not multiple of tile, zero-length) and race-probe (repeat-run nondeterminism, LDS barrier stress) canaries to the AK keep gate for HIP and CPU kernels. (Catches silent boundary/race bugs in new P6/P7 kernels before keep decisions.)
- **Execution & hold conditions:** Non-inference test authoring; canaries are correctness gates allowed under op-ak-hold.
- **Six-control rigor / conformance:** (1) boundary-shape matrix per op; (2) 100x repeat-run determinism; (3) seeded fault injection proves canary fires; (4) zero false positives on current champions; (5) runtime budget cap; (6) report per-op coverage.
- **Sufficiency / stop rule:** Done when canaries cover all P6/P7 touched ops with injected-fault detection; retire any canary with zero yield after one campaign. Broader trigger: none.

```text
- [ ] **AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1** [non-inference] Add TensorLean-style boundary-shape canaries (`intake-3453`: tail tiles, non-multiple-of-tile `ne`, zero-length) and TensorRace-style race probes (`intake-3462`: 100x repeat-run determinism, LDS barrier stress) to the AK cross-workload keep gate (`test-backend-ops.cpp:L10596-10601`) for HIP and CPU kernels touched by `MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1` and `CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1`, proving each canary with a seeded fault injection.
      · done when: Canary suite runs in the AK keep gate, detects seeded boundary and race faults for every touched op, and shows zero false positives on current champions within a stated runtime budget.
      · gate: none        · inputs: `handoffs/active/autokernel-akx-program.md`
```
- **Brief:** `--where epyc-llama:tests/test-backend-ops.cpp, epyc-root:scripts/autokernel/` · `--approach` "Generate boundary-shape matrices per op, add repeat-run determinism and LDS stress modes, and validate each canary against a seeded fault before enabling it in the keep gate." · `--acceptance` "Verified: Canary suite runs in the AK keep gate, detects seeded boundary and race faults for every touched op, and shows zero false positives on current champions within a stated runtime budget."

### P9 — MEMRL-RAW-LOG-HYBRID-FTS5-AND-MEME-EVAL-1 (`handoffs/active/memory-program.md` · `## Track: repl-session-memory-maturity`)

- **Project decision:** Establish a hybrid FTS5 + dense + reranker raw-log retrieval baseline with explicit tombstone/dependency rows and a patched local agent-memory-benchmarks + MEME runner before any Mem-inf / EvoEmbedding investment.
- **Covered sources & ledger:** intake-3442, intake-3443, intake-3486, intake-3487, intake-3488, intake-3489, intake-3500, intake-3501, intake-3510 (`L09`).
- **Pinned implementation gap:** epyc-orchestrator@ab2f9aa orchestration/repl_memory/strategy_store.py (SQLite FTS5 + FAISS mirrors), orchestration/repl_memory/faiss_store.py. — strategy_store.py already has FTS5 + FAISS mirrors but no fused hybrid+reranker path; Naive RAG (intake-3488) won 6/7 settings with dense+reranker; Storage Is Not Memory (intake-3489) shows BM25 alone 80.45% trails dense 86.17%; MEME (intake-3501) shows all 6 memory systems fail Deletion/Cascade/Absence (3% Cascade, 2% Absence, BM25 0.27 Deletion); we have no deletion/cascade semantics or local benchmark runner.
- **Operational change & benefit:** Hybrid FTS5+dense+reranker retrieval over raw logs, tombstone and dependency rows for deletion/cascade, and a patched local agent-memory-benchmarks (intake-3443/3487, Clavia patches intake-3500) + MEME (intake-3501/3510) runner on local models. (Gives memory work a measured floor and closes the deletion/cascade/absence failure class before buying heavier memory systems; Hatchery verified DolphinBench/LongMemEval/CL-Bench results only (intake-3442 anchor 5 'no' row not cited).)
- **Execution & hold conditions:** Non-inference code + offline evals using already-served local models off-peak; no new model servers.
- **Six-control rigor / conformance:** (1) BM25-only, dense-only, hybrid, hybrid+reranker arms; (2) same embedder and corpus across arms; (3) MEME Deletion/Cascade/Absence reported separately; (4) fixed seeds and frozen question sets; (5) latency per query stated; (6) failures classified by reason.
- **Sufficiency / stop rule:** Stop adding arms once hybrid+reranker is within noise of the best arm at N/2; M6 (Mem-inf/EvoEmbedding) stays dormant unless the baseline leaves a stated gap. Broader trigger: M6.

```text
- [ ] **MEMRL-RAW-LOG-HYBRID-FTS5-AND-MEME-EVAL-1** [non-inference] Build a hybrid SQLite FTS5 + dense + reranker raw-log retrieval baseline on `strategy_store.py`'s existing FTS5/FAISS mirrors (Naive RAG `intake-3488` won 6/7 with dense+reranker; `intake-3489` BM25 80.45% vs dense 86.17%), add explicit tombstone and dependency rows for deletion/cascade (MEME `intake-3501`/`intake-3510`: 3% Cascade, 2% Absence), and patch a local `agent-memory-benchmarks` runner (`intake-3443`, `intake-3487`, `intake-3500`, `intake-3486`) scoring BM25/dense/hybrid/hybrid+reranker arms; Hatchery (`intake-3442`) cited only for verified DolphinBench/LongMemEval/CL-Bench results.
      · done when: Local runner reports BM25/dense/hybrid/hybrid+reranker accuracy and per-query latency on agent-memory-benchmarks plus MEME Deletion/Cascade/Absence with tombstone/dependency rows, with failures classified by reason.
      · gate: none        · inputs: `handoffs/active/memory-program.md`
```
- **Brief:** `--where epyc-orchestrator:orchestration/repl_memory/strategy_store.py, epyc-orchestrator:orchestration/repl_memory/faiss_store.py, epyc-orchestrator:tests/` · `--approach` "Fuse FTS5 and FAISS candidates with reciprocal-rank fusion plus a local reranker, add tombstone/dependency tables, and port agent-memory-benchmarks + MEME to a local runner with frozen question sets." · `--acceptance` "Verified: Local runner reports BM25/dense/hybrid/hybrid+reranker accuracy and per-query latency on agent-memory-benchmarks plus MEME Deletion/Cascade/Absence with tombstone/dependency rows, with failures classified by reason."

### P10 — ROUTING-EMEANS-SPHERICAL-AB-1 (`handoffs/active/routing-program.md` · `## Track: routing-program`)

- **Project decision:** Offline A/B of standalone spherical NumpyEmeans vs Euclidean MiniBatchKMeans(seed=42, batch=256) in routing_graph.py, keeping BGE-large and embeddinggemma2 embedders unchanged.
- **Covered sources & ledger:** intake-3441, intake-3271 (`L10`).
- **Pinned implementation gap:** epyc-orchestrator@ab2f9aa orchestration/repl_memory/routing_graph.py:L252-320 (MiniBatchKMeans seed=42 batch=256); orchestration/routing_classifier_manifest.yaml:L12-18 (embeddinggemma2 256d). — intake-3441 code audit overturned two intake-3271 claims: faiss contrib/e_means ships spherical (e_means_spherical.py) and Triton/PyTorch/NumPy CPU backends, but orchestrator faiss-cpu 1.13.2 lacks its C++ bindings and MI210 falls back to slow FP32 PyTorch; routing_graph.py clusters with Euclidean MiniBatchKMeans while retrieval uses IndexFlatIP (cosine).
- **Operational change & benefit:** Vendor the standalone NumpyEmeans spherical path and A/B it against MiniBatchKMeans on the routing graph clustering with identical embeddings; no embedder change, no IVF. (Only potential win is cosine-objective alignment with IndexFlatIP (no speed win at k<=20); IVF training pays off only above ~10^6-10^7 vectors.)
- **Execution & hold conditions:** Offline non-inference routing replay; no live routing change.
- **Six-control rigor / conformance:** (1) identical embeddings and k; (2) 5 seeds per arm; (3) held-out routing replay accuracy; (4) cluster purity/silhouette under cosine; (5) runtime stated; (6) A/A floor between MiniBatchKMeans seeds.
- **Sufficiency / stop rule:** Keep MiniBatchKMeans unless spherical e-means beats the A/A floor on held-out routing replay. Broader trigger: M4 (PLE PQ) is separate.

```text
- [ ] **ROUTING-EMEANS-SPHERICAL-AB-1** [non-inference] Offline A/B standalone spherical `NumpyEmeans` (`intake-3441`: faiss `contrib/e_means` ships `e_means_spherical.py` + NumPy CPU backend; overturns `intake-3271`) against Euclidean `MiniBatchKMeans(seed=42, batch=256)` in `epyc-orchestrator:orchestration/repl_memory/routing_graph.py:L252-320 @ ab2f9aa` with identical BGE-large (1024d) / embeddinggemma2 (256d, `routing_classifier_manifest.yaml:L12-18`) embeddings, scoring held-out routing replay against the IndexFlatIP cosine objective.
      · done when: Offline report over 5 seeds per arm gives held-out routing replay accuracy, cosine purity and runtime for spherical e-means vs MiniBatchKMeans with an A/A floor, and a keep/close verdict (embedders unchanged).
      · gate: none        · inputs: `handoffs/active/routing-program.md`
```
- **Brief:** `--where epyc-orchestrator:orchestration/repl_memory/routing_graph.py, epyc-orchestrator:tests/` · `--approach` "Add a clustering-backend switch to routing_graph.py, vendor NumpyEmeans spherical, and replay held-out routing decisions with both backends over 5 seeds." · `--acceptance` "Verified: Offline report over 5 seeds per arm gives held-out routing replay accuracy, cosine purity and runtime for spherical e-means vs MiniBatchKMeans with an A/A floor, and a keep/close verdict (embedders unchanged)."

### P11 — HARNESS-COST-LEDGER-AND-TOOLCAP-AB-1 (`handoffs/active/context-and-token-economy.md` · `## Track: tool-output-compression`)

- **Project decision:** Add a per-task harness cost ledger and A/B a 2,000-token tool-output cap on our coding-agent harness.
- **Covered sources & ledger:** intake-3458, intake-3491 (`L11`).
- **Pinned implementation gap:** handoffs/active/context-and-token-economy.md:L319 (## Track: tool-output-compression). — HarnessTax (intake-3458) found a 2,000-token tool-output cap cut cost 14-26% with zero detectable success drop; Prompt-Induced Waste (intake-3491) attributes waste to reasoning/effort/harness design; we have no per-task token-cost ledger to measure either.
- **Operational change & benefit:** Per-task ledger of prompt/tool-output/reasoning tokens and a capped-vs-uncapped tool-output A/B on a fixed coding task set. (Measures and likely reduces token cost without success loss.)
- **Execution & hold conditions:** Non-inference harness code; the A/B uses already-served models off-peak.
- **Six-control rigor / conformance:** (1) fixed task set and seeds; (2) paired capped/uncapped runs; (3) success with CI; (4) token cost by category; (5) truncation-caused failures classified; (6) futility look at N/2.
- **Sufficiency / stop rule:** Adopt the cap only if success stays within CI and cost drops; stop at N/2 if flat. Broader trigger: none.

```text
- [ ] **HARNESS-COST-LEDGER-AND-TOOLCAP-AB-1** [non-inference] Add a per-task harness cost ledger (prompt, tool-output and reasoning tokens) and A/B a 2,000-token tool-output cap on a fixed coding task set (HarnessTax `intake-3458`: 14-26% cost cut with zero detectable success drop; Prompt-Induced Waste `intake-3491`), classifying truncation-caused failures.
      · done when: Paired capped vs uncapped runs report success with CI, token cost by category and truncation-caused failures, with an adopt/close verdict and an N/2 futility look.
      · gate: none        · inputs: `handoffs/active/context-and-token-economy.md`
```
- **Brief:** `--where epyc-orchestrator:src/ (tool-output path), epyc-root:scripts/benchmark/` · `--approach` "Instrument token accounting per task, add a configurable tool-output cap, and run paired capped/uncapped evaluations on a frozen task set." · `--acceptance` "Verified: Paired capped vs uncapped runs report success with CI, token cost by category and truncation-caused failures, with an adopt/close verdict and an N/2 futility look."

### P12 — EV-RLVR-MULTISEED-AND-BEHAVIOR-TAXONOMY-1 (`handoffs/active/eval-tower-program.md` · `## Track: scoring-infra-standardization`)

- **Project decision:** Require multi-seed pass@k reporting and a behavior taxonomy for coding-agent evals in the eval tower.
- **Covered sources & ledger:** intake-3459, intake-3469 (`L12`).
- **Pinned implementation gap:** handoffs/active/eval-tower-program.md:L273 (## Track: scoring-infra-standardization), L382 (EV-33 bwrap [x]). — Small-model RLVR (intake-3459) shows single-seed pass@1 hides a 52 pp spread and 22/30 pass@64 regressions below base; Beyond Resolution Rates (intake-3469) shows behavioral drivers matter beyond resolution rate; our scorers report single-seed pass@1.
- **Operational change & benefit:** Multi-seed (>=3) pass@1 with spread and pass@k reporting plus a behavior-taxonomy tag set in the scoring infra. (Prevents promoting models/checkpoints on seed noise or hidden pass@k regressions.)
- **Execution & hold conditions:** Non-inference scorer/report changes; reuse existing eval outputs where possible.
- **Six-control rigor / conformance:** (1) >=3 seeds; (2) spread reported; (3) pass@k vs base; (4) taxonomy inter-rater check; (5) backward-compatible report; (6) regression detection fixture.
- **Sufficiency / stop rule:** Done when reports carry spread and pass@k and the fixture catches a seeded regression. Broader trigger: none.

```text
- [ ] **EV-RLVR-MULTISEED-AND-BEHAVIOR-TAXONOMY-1** [non-inference] Add multi-seed (>=3) pass@1 with spread, pass@k vs base, and a coding-agent behavior taxonomy to the eval tower scoring infra (small-model RLVR `intake-3459`: single-seed pass@1 hides a 52 pp spread and 22/30 pass@64 regressions below base; `intake-3469` behavioral drivers), with a regression-detection fixture.
      · done when: Eval reports carry seed spread, pass@k vs base and behavior-taxonomy tags, and a seeded pass@k regression fixture is detected.
      · gate: none        · inputs: `handoffs/active/eval-tower-program.md`
```
- **Brief:** `--where epyc-root:scripts/benchmark/, epyc-orchestrator:src/ (scorers)` · `--approach` "Extend the scoring schema with seed and k dimensions, compute spread and pass@k, add a taxonomy tagger, and add a seeded-regression fixture." · `--acceptance` "Verified: Eval reports carry seed spread, pass@k vs base and behavior-taxonomy tags, and a seeded pass@k regression fixture is detected."

## Dormant monitors (`M1`-`M6`) & knowledge-only closures (`K1`-`K4`)

- **M1 (`monitor` · `handoffs/active/speculative-decoding.md`):** DFlash2 GGUF port, DSpine2 / SpecForge drafter training and GTO / LK-loss / VSD draft-training methods (intake-3439, intake-3440, intake-3464, intake-3479, intake-3480, intake-3481, intake-3496, intake-3497, intake-3507, intake-3508, intake-3509). *Trigger:* Open ONLY if P3 built-in MTP AL leaves material headroom below RadixArk AL 4.354 AND P5 finds a loader-compatible drafter layout. *Basis:* Dormant: built-in Qwen4 MTP must be measured first (P3); DFlash2 AL 4.354 is GB300 NVFP4-only and ~9% above built-in MTP ceiling 4.0; drafter training needs GPU-hours we do not schedule speculatively.
- **M2 (`monitor` · `handoffs/active/kv-cache-program.md`):** HiSparse GPU-as-Cache hierarchical sparse KV, XPool, UlaCache, JigSLO and GPU multitasking (intake-3452, intake-3477, intake-3478, intake-3483, intake-3498). *Trigger:* Open ONLY when a sparse-attention model is served on MI210 with KV exceeding HBM, using HiSparse (existing SGLang HIP kernel) topology first. *Basis:* Dormant: XPool's 3.44x assumes G≈C; on our G<<C box (64 GiB HBM vs 1,152 GiB DDR5) HiSparse GPU-as-Cache is the right topology; no current served model exceeds HBM KV.
- **M3 (`monitor` · `handoffs/active/quantization-and-low-bit.md`):** SAW-INT4 plain-INT4 KV cache as the MI210 low-bit KV reference (intake-3451, intake-3476, intake-3494, intake-3506). *Trigger:* Open ONLY if P3 shows KV capacity, not weights, limits MI210 np/ctx for Qwen4, and only with a per-request latency guard. *Basis:* Dormant: SAW-INT4 (intake-3476/3494) is the plain-INT4 MI210-compatible reference but warns of a 32.7 -> 14.7 tok/s per-request drop; Dovetail FP4 KV needs FP8 MMA absent on MI210 (K1).
- **M4 (`monitor` · `handoffs/active/quantization-and-low-bit.md`):** e-means-trained PQ/VQ codebooks compressing the Qwen4 PLE table (intake-3441, intake-3431). *Trigger:* Open ONLY if host PLE residency (21.8 GB Q8_0) becomes a binding constraint AND a BF16 KLD gate plus a new llama.cpp PQ gather op are scoped. *Basis:* Dormant: e-means cannot replace learned token embeddings; at most it trains offline PQ/VQ codebooks for the 10M x 2048 PLE table (~16x residency saving, not a decode speedup); PLE is host-mmapped so HBM is not the constraint.
- **M5 (`monitor` · `handoffs/active/deepseek-v41-flash-evaluation.md`):** Looped DeepSeek-V4.1 recurrent checkpoints and EXL3/STQ/MXFP4 loop trainer (intake-3445, intake-3446, intake-3490). *Trigger:* Open ONLY if an independent, same-harness, multi-seed replication shows a statistically significant gain over the same DS41 baseline. *Basis:* Dormant: 75.8% -> 84.8% is 3/33 problems (McNemar p=0.25, not significant) with a DeepInfra-vs-vLLM baseline confound and @300/@250 checkpoint cherry-picking; the eval kit is banned (K3).
- **M6 (`monitor` · `handoffs/active/memory-program.md`):** Mem-inf test-time evolving memory embeddings, EvoEmbedding and LMEB (intake-3457, intake-3467, intake-3468). *Trigger:* Open ONLY if P9's hybrid FTS5+dense+reranker baseline leaves a stated gap on our local runner. *Basis:* Dormant: Mem-inf reaches 87.9% on matched LoCoMo (not 95.0%) and EvoEmbedding encodes 5.8x slower; P9 baseline first.
- **K1 (`knowledge-only` · `handoffs/active/autokernel-akx-program.md`):** Declined: Dovetail FP8-MMA FP4 KV on MI210 and unreproducible Strata throughput / draft-vocab claims (intake-3436, intake-3451). *Basis:* Closed: Dovetail requires FP8 MMA that gfx90a lacks; Strata 279.6/319.6 tok/s numbers are unreproducible and the README draft-vocab pack claim was overturned by code audit (reduced EN 40.5K draft vocab would need per-slice code/non-English acceptance gates). Transferable Strata kernels are folded into P6/P7.
- **K2 (`knowledge-only` · `handoffs/active/routing-program.md`):** Superseded: filesystem-memory benchmark, Factory Router and TrueMemory (intake-3444, intake-3448, intake-3502, intake-3511, intake-3512). *Basis:* Closed: Factory Router is product documentation without a reproducible routing method beyond our existing LRC1 policy; filesystem-memory and TrueMemory claims are subsumed by P9's hybrid baseline and MEME deletion/cascade evaluation.
- **K3 (`knowledge-only` · `handoffs/active/stack-lifecycle-program.md`):** Security quarantine: dsv41-loop-eval kit banned; SlowMist fake-Qwen report unverified (intake-3447, intake-3460). *Basis:* Closed: dsv41-loop-eval has 7 security hazards and is banned from execution; intake-3460 (SlowMist) is HTTP 403 stage1-unverified and contributes zero figures; live defense rests on dive-verified intake-3182 + P2 gguf_security_gate.py/SEC-ART-4; EV-33 bwrap is already [x] at eval-tower-program.md:L382.
- **K4 (`knowledge-only` · `handoffs/active/speculative-decoding.md`):** Closed threads and errata: DSDE Table 4 CNNDM attribution and Hatchery hierarchy claim (intake-3470, intake-3442). *Basis:* Closed: second-reader 'no' rows recorded without auto-overturn: intake-3470 Table 4 CNNDM 234% belongs to AdaEDL, not WVIR (WVIR 234% is GSM8K); intake-3442 anchor 5 defines L0 hot cache only and does not prove hierarchy implementation/evaluation.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| L01 | intake-3431, intake-3433, intake-3471, intake-3473, intake-3474, intake-3492, intake-3503, intake-3504 | Make Qwen4-35B-A3B ggml-org GGUFs loadable on an experimental epyc-llama branch by syncing llama.cpp #33380 -> #33626 -> #31185 plus the upstream HIP-enabled lightning-indexer, with a transformers reference-logit oracle, without touching frozen v11. | P1 / QWEN4-35B-SYNC-ORACLE-1 |
| L02 | intake-3472, intake-3493, intake-3505 | Close the five verified Qwen4 tokenizer/parser hazards and extend gguf_security_gate.py + SEC-ART-4 template pinning to the Qwen4 compat Jinja template before any Qwen4 GGUF is served. | P2 / SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1 |
| L03 | intake-3432, intake-3434 | Measure Qwen4-35B-A3B Q8_0 on MI210 with host-mmapped PLE (21.8 GB) and on 4x24T CPU, audit the anomalous ggml-org Q8_0 KLD (0.0359) against BF16, and measure built-in MTP acceptance before any DFlash2 investment. | P3 / QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 |
| L04 | intake-3432, intake-3434 | Prepare (not apply) the 14-file Qwen3.6-35B-A3B-MTP-Q8_0 -> Qwen4-35B-A3B swap package for frontdoor :8070 and its aliases plus dashboards, gated on P3 evidence and P2 fixtures. | P4 / QWEN4-35B-LINEUP-SWAP-PACKAGE-1 |
| L05 | intake-3435, intake-3454, intake-3455, intake-3456, intake-3463, intake-3465, intake-3466, intake-3470, intake-3482, intake-3484, intake-3485, intake-3495, intake-3499, intake-2725 | Offline-audit the RadixArk Qwen4 DFlash2 drafter config for a GGUF port and fold budget/curve-aware depth-control lessons (CurveK, Nightjar, AdaEDL, DSDE, BASS, Budget-Decides-Drafter, HeadStart) into the existing SpecFit controller spec. | P5 / INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1 |
| L06 | intake-3436, intake-3437, intake-3438, intake-3450, intake-3461, intake-3475 | Port fa4-amd CU-aware split-KV decode + AOT cache validation and MiniMax-M4 speculative online-softmax skip (top-1 block moved to position 0) to gfx90a wave64, folding transferable Strata route_and_plan / shexp-concat ideas. | P6 / MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1 |
| L07 | intake-3449 | Test paged-kv #70's x86 long-context FA recovery (software prefetch + head-major KV layout) on Zen 5 CPU flash-attention, plus the CPU half of the Strata shexp-gate concat. | P7 / CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1 |
| L08 | intake-3453, intake-3462 | Adopt TensorLean bounds/boundary-condition and TensorRace data-race lessons as cheap AK correctness canaries (edge shapes, tail tiles, LDS race probes) without adopting the formal toolchains. | P8 / AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 |
| L09 | intake-3442, intake-3443, intake-3486, intake-3487, intake-3488, intake-3489, intake-3500, intake-3501, intake-3510 | Establish a hybrid FTS5 + dense + reranker raw-log retrieval baseline with explicit tombstone/dependency rows and a patched local agent-memory-benchmarks + MEME runner before any Mem-inf / EvoEmbedding investment. | P9 / MEMRL-RAW-LOG-HYBRID-FTS5-AND-MEME-EVAL-1 |
| L10 | intake-3441, intake-3271 | Offline A/B of standalone spherical NumpyEmeans vs Euclidean MiniBatchKMeans(seed=42, batch=256) in routing_graph.py, keeping BGE-large and embeddinggemma2 embedders unchanged. | P10 / ROUTING-EMEANS-SPHERICAL-AB-1 |
| L11 | intake-3458, intake-3491 | Add a per-task harness cost ledger and A/B a 2,000-token tool-output cap on our coding-agent harness. | P11 / HARNESS-COST-LEDGER-AND-TOOLCAP-AB-1 |
| L12 | intake-3459, intake-3469 | Require multi-seed pass@k reporting and a behavior taxonomy for coding-agent evals in the eval tower. | P12 / EV-RLVR-MULTISEED-AND-BEHAVIOR-TAXONOMY-1 |
| L13 | intake-3439, intake-3440, intake-3464, intake-3479, intake-3480, intake-3481, intake-3496, intake-3497, intake-3507, intake-3508, intake-3509 | Monitor DFlash2 GGUF port, DSpine2 / SpecForge drafter training and GTO / LK-loss / VSD draft-training methods | M1 |
| L14 | intake-3452, intake-3477, intake-3478, intake-3483, intake-3498 | Monitor HiSparse GPU-as-Cache hierarchical sparse KV, XPool, UlaCache, JigSLO and GPU multitasking | M2 |
| L15 | intake-3451, intake-3476, intake-3494, intake-3506 | Monitor SAW-INT4 plain-INT4 KV cache as the MI210 low-bit KV reference | M3 |
| L16 | intake-3441, intake-3431 | Monitor e-means-trained PQ/VQ codebooks compressing the Qwen4 PLE table | M4 |
| L17 | intake-3445, intake-3446, intake-3490 | Monitor Looped DeepSeek-V4.1 recurrent checkpoints and EXL3/STQ/MXFP4 loop trainer | M5 |
| L18 | intake-3457, intake-3467, intake-3468 | Monitor Mem-inf test-time evolving memory embeddings, EvoEmbedding and LMEB | M6 |
| L19 | intake-3436, intake-3451 | Record Declined: Dovetail FP8-MMA FP4 KV on MI210 and unreproducible Strata throughput / draft-vocab claims as knowledge-only / declined | K1 |
| L20 | intake-3444, intake-3448, intake-3502, intake-3511, intake-3512 | Record Superseded: filesystem-memory benchmark, Factory Router and TrueMemory as knowledge-only / declined | K2 |
| L21 | intake-3447, intake-3460 | Record Security quarantine: dsv41-loop-eval kit banned; SlowMist fake-Qwen report unverified as knowledge-only / declined | K3 |
| L22 | intake-3470, intake-3442 | Record Closed threads and errata: DSDE Table 4 CNNDM attribution and Hatchery hierarchy claim as knowledge-only / declined | K4 |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-2725",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P5: NarrowSpec: Draft Hidden Width Need Not Match the Target in Speculative Decoding — routed to P5 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3271",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P10: e-means: outperforming k-means — routed to P10 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3431",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P1: Qwen/Qwen4-35B-A3B — routed to P1 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3432",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md",
        "handoffs/active/stack-lifecycle-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P3/P4: Welcome Qwen 4: Cutting-edge intelligence on-device — routed to P3/P4 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3433",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P1: ggml-org/llama.cpp PR #33626 — model: qwen4 — routed to P1 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3434",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md",
        "handoffs/active/stack-lifecycle-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P3/P4: ggml-org/Qwen4-35B-A3B-GGUF — routed to P3/P4 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3435",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P5: RadixArk/Qwen4-35B-A3B-Dflash2 — routed to P5 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3436",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P6: Strata qwen4-opt fork - Qwen4-35B-A3B at 319.6 tok/s on a single RTX 3090 — routed to P6 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3437",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P6: MiniMax-M4 - Scaling Model Intelligence Under Compute Constraints — routed to P6 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3438",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P6: fa4-amd — routed to P6 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3439",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M1: GLM-5.3-Flash DSpine2 — dormant monitor M1; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3440",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M1: 0xSero/dspine-trainer — train a DSpine speculative-decoding drafter on your own data — dormant monitor M1; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3441",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P10: e-means: outperforming k-means in one-tenth the epochs — routed to P10 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3442",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P9: The bitter lesson for agent memory — routed to P9 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3443",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P9: Agent Memory Benchmarks — routed to P9 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3444",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 K2: Benchmarking AI Agent Memory: Is a Filesystem All You Need? — knowledge-only closure K2; no checkbox."
      ]
    },
    {
      "id": "intake-3445",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M5: Looped DeepSeek-V4.1: Making a 552B Frontier Model Smarter and Faster — dormant monitor M5; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3446",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M5: sliderforthewin/Looped-DeepSeek-V4.1-Flash — dormant monitor M5; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3447",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 K3: jasontitus/dsv41-loop-eval — installer & eval kit — knowledge-only closure K3; no checkbox."
      ]
    },
    {
      "id": "intake-3448",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 K2: Factory Router — Factory documentation — knowledge-only closure K2; no checkbox."
      ]
    },
    {
      "id": "intake-3449",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P7: paged-kv: win back the long-context speed #70 cost on x86 — routed to P7 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3450",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P6: SiblingAttention: Efficient Prefill-Decode Attention Parallelism via Tensor-Vector Specialization — routed to P6 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3451",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M3: Dovetail: Enabling FP4 KV Cache for Efficient LLM Serving on FP8-Capable GPUs — dormant monitor M3; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3452",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M2: XPool: A Zero-Redundancy, Near-Zero-Overhead Multi-Tier KV Pool for Sparse-Attention LLM Serving — dormant monitor M2; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3453",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P8: TensorLean: Formal Verification of Production GPU Kernels — routed to P8 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3454",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P5: The Budget Decides the Drafter: Cross-Entropy Rates for Speculative Decoding — routed to P5 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3455",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P5: HeadStart: Verifier-Guided Parallel Drafting for Speculative Decoding — routed to P5 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3456",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P5: CurveK: Throughput-Curve Estimation for Batched Speculative Decoding — routed to P5 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3457",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M6: Test-time Evolving Memory Embedding Models — dormant monitor M6; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3458",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/context-and-token-economy.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P11: HarnessTax: How Much Does the Harness Matter for Coding Agents? — routed to P11 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3459",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P12: What Standard Evaluation Misses in Small-Model RLVR: Evidence from 30 Countdown Training Runs — routed to P12 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3460",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 K3: stage1-unverified (HTTP 403 Medium anti-bot wall, never bypassed); zero figures cited; live defense covered by dive-verified intake-3182 + P2 SEC-ART-4 / gguf_security_gate.py."
      ]
    },
    {
      "id": "intake-3461",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P6: MiniMax Sparse Attention — routed to P6 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3462",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P8: TensorRace: Verifying Data-Race Freedom of Modern GPU Kernels — routed to P8 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3463",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P5: Where Draft Trees Lose Target Mass: Exit-Guided Speculative Decoding — routed to P5 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3464",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M1: Variational Speculative Decoding: Rethinking Draft Training from Token Likelihood to Sequence Acceptance — dormant monitor M1; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3465",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P5: When Parallel Drafter Meets Parallel Speculative Decoding — routed to P5 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3466",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P5: Nightjar: Dynamic Adaptive Speculative Decoding for Large Language Models Serving — routed to P5 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3467",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M6: EvoEmbedding: Evolvable Representations for Long-Context Retrieval and Agentic Memory — dormant monitor M6; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3468",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M6: LMEB: Long-horizon Memory Embedding Benchmark — dormant monitor M6; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3469",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P12: Beyond Resolution Rates: Behavioral Drivers of Coding Agent Success and Failure — routed to P12 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3470",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P5: DSDE: Dynamic Speculative Decoding with KLD Stability for Real-World Serving — routed to P5 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3471",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P1: huggingface/transformers PR #51678 'Add qwen4' — routed to P1 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3472",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/stack-lifecycle-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P2: Qwen4 README: Qwen4 Tokenizer — routed to P2 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3473",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P1: ggml-org/llama.cpp PR #33380 'qwen4exp : simplify the PLE conv graph' — routed to P1 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3474",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P1: ggml-org/llama.cpp PR #31185 'feat: external PLE file loading' — routed to P1 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3475",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P6: MiniMax Sparse Attention — routed to P6 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3476",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M3: SAW-INT4: System-AWare 4-Bit KV-Cache Quantization for Real-World LLM Serving — dormant monitor M3; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3477",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M2: HiSparse: Scaling Sparse-Attention Decoding with Hierarchical KV Cache Management — dormant monitor M2; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3478",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M2: UlaCache: Unified Logical Addressing for Sparse LLM Serving — dormant monitor M2; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3479",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M1: DSpine2 dspine2_model.py — DFlash2 backbone + DSpine AdjacentInjection — dormant monitor M1; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3480",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M1: SpecForge specforge/algorithms/dspine @ 2dadea10 — dormant monitor M1; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3481",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M1: Bridging Draft Policy Misalignment: Group Tree Optimization for Speculative Decoding — dormant monitor M1; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3482",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P5: CurveK: Throughput-Curve Estimation for Batched Speculative Decoding — repository audit — routed to P5 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3483",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M2: JigSLO: Solving the Resource Puzzle for Efficient Multi-LLM Serving — dormant monitor M2; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3484",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P5: BASS: Batched Attention-optimized Speculative Sampling — routed to P5 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3485",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P5: AdaEDL: Early Draft Stopping for Speculative Decoding of Large Language Models via an Entropy-based Lower Boun — routed to P5 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3486",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P9: clavia-labs/tardigrade — durable event-sourced actor framework — routed to P9 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3487",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P9: clavia-labs/agent-memory-benchmarks — routed to P9 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3488",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P9: Is Complex Agentic Memory Always Needed? Naive RAG Is Stronger Than We Thought — routed to P9 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3489",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P9: Storage Is Not Memory: A Retrieval-Centered Architecture for Agent Recall — routed to P9 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3490",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M5: EXL3 / STQ / MXFP4 Recurrent Trainer & vLLM Loop Plugin for DeepSeek-V4.1 — dormant monitor M5; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3491",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/context-and-token-economy.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P11: Prompt-Induced Waste in Coding Agents: Reasoning, Effort, Harness Design, and End-to-End Cost — routed to P11 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3492",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P1: transformers models/qwen4_exp/modeling_qwen4_exp.py — routed to P1 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3493",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/stack-lifecycle-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P2: Qwen4 reference chat encoder encoding_qwen4.py — routed to P2 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3494",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M3: togethercomputer/saw-int4 repository README — dormant monitor M3; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3495",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P5: SpecForge dflash2.py — DFlash2 draft model — routed to P5 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3496",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M1: SpecForge fused_loss.py — fused/eager speculative draft losses incl. ce_l1_loss — dormant monitor M1; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3497",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M1: hsj576/GTO — Group Tree Optimization repository README — dormant monitor M1; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3498",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M2: Towards Efficient and Practical GPU Multitasking in the Era of LLM — dormant monitor M2; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3499",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P5: The Synergy of Speculative Decoding and Batching in Serving Large Language Models — routed to P5 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3500",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P9: Clavia provider patches — routed to P9 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3501",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P9: MEME: Multi-entity & Evolving Memory Evaluation — routed to P9 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3502",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 K2: TrueMemory README — knowledge-only closure K2; no checkbox."
      ]
    },
    {
      "id": "intake-3503",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P1: Qwen4-35B-A3B config.json — routed to P1 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3504",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P1: transformers masking_utils.py — routed to P1 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3505",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/stack-lifecycle-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P2: tokenization_qwen4.py — routed to P2 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3506",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M3: saw-int4 BDR env vars — dormant monitor M3; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3507",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M1: SpecForge _fused_logits_loss_triton.py — dormant monitor M1; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3508",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M1: LK Losses: direct acceptance-rate optimization for speculative drafter training — dormant monitor M1; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3509",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 M1: husj576/GTO-qwen3-8B model card — dormant monitor M1; trigger recorded in plan, no checkbox."
      ]
    },
    {
      "id": "intake-3510",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 P9: MEME: Multi-Entity & Evolving Memory Evaluation — routed to P9 with owner-bound checkbox(es)."
      ]
    },
    {
      "id": "intake-3511",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 K2: TrueMemory architecture.md — knowledge-only closure K2; no checkbox."
      ]
    },
    {
      "id": "intake-3512",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-4 morning-brief Stage-3 K2: TrueMemory LoCoMo BENCHMARK_RESULTS.md — knowledge-only closure K2; no checkbox."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Make Qwen4-35B-A3B ggml-org GGUFs loadable on an experimental epyc-llama branch by syncing llama.cpp #33380 -> #33626 -> #31185 plus the upstream HIP-enabled lightning-indexer, with a transformers reference-logit oracle, without touching frozen v11.",
      "implementation_ref": "epyc-llama@32a68f0 src/models/qwen4exp.cpp:L107 (only case 48), L159 (unguarded n_expert_used divide), L211 (2D {k,hc_dim} PLE conv), L1270-1271 (MoE-only assert); src/llama-vocab.cpp:L2218 (no 'qwen4' pre-tokenizer alias); ggml/src/ggml-cuda/lightning-indexer.cu:L6-237,L468-488 (!GGML_USE_HIP fallback); tests/test-backend-ops.cpp:L10596-10601 (test_qsa_sparse_attn).",
      "gap": "Cherry-picking #33626 alone cannot load ggml-org Qwen4 GGUFs: epyc-llama@32a68f0 is 2,923 commits behind the #33626 base 45b8962 (1,358 diff lines in qwen4exp.cpp); the 3D {k,1,hc_dim} PLE conv + TENSOR_ALLOW_RESHAPE (#33380), case 40 35B_A3B + dense-FFN guard + tokenizer_pre=='qwen4' + Qwen4-35B-A3B.jinja (#33626) and --ple split conversion (#31185) are all missing, and lightning-indexer is still HIP-gated (upstream removed !GGML_USE_HIP and renamed test_qsa_sparse_attn -> test_topk_qsa).",
      "operational_change": "Ordered sync #33380 -> #33626 -> #31185 + upstream HIP lightning-indexer on an experimental branch off production-consolidated-v11, retaining 2D Flash-Next GGUF loadability, plus a transformers modeling_qwen4_exp.py / masking_utils.py reference-logit oracle on fixed prompts.",
      "benefit_direction": "Unblocks every downstream Qwen4 packet (P3/P4/P5) with a load-and-logit-correct build while keeping existing Qwen3.8-Flash-Next 2D-PLE GGUFs loadable.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Offline non-inference build + CPU unit/oracle tests on S3/S2 spare cores; experimental branch only, zero frozen v11 mutation.",
      "closure_basis": "Immediate bounded work retained as P1 (QWEN4-35B-SYNC-ORACLE-1); live serving activation gated on acceptance criteria."
    },
    "P2": {
      "project_objective": "Close the five verified Qwen4 tokenizer/parser hazards and extend gguf_security_gate.py + SEC-ART-4 template pinning to the Qwen4 compat Jinja template before any Qwen4 GGUF is served.",
      "implementation_ref": "epyc-root@5c00afcea scripts/utils/gguf_security_gate.py:L81-82 (gate 1.0.0, receipt gguf-security-scan-receipt/1), L2791 (template analysis), L3493 (verdict), L4232-4233 (--require-base fail-closed); handoffs/active/stack-lifecycle-program.md:L175 (SEC-ART-4 open).",
      "gap": "Qwen4 encoding_qwen4.py / tokenization_qwen4.py (intake-3472/3493/3505) show: (a) the unsanitized compat Jinja template turns user-typed <think>/<|im_start|>/<tool_call> into control IDs 248044..248319; (b) </parameter> and </function> inside tool args are not escaped; (c) schema-less json.loads turns string \"75001\" into int 75001; (d) text between tool calls is silently dropped; (e) bare encode() defaults to allow_special=True. SEC-ART-4 served-template pins remain open at stack-lifecycle-program.md:L175.",
      "operational_change": "Add a Qwen4 token/parser conformance suite and gguf_security_gate.py template rules (control-token injection, unescaped tool-arg closers, schema-typed argument parsing, inter-call text retention, allow_special=False default) and bind the Qwen4 template SHA into the SEC-ART-4 served_template_sha256 pin.",
      "benefit_direction": "Prevents user-text control-token injection, tool-call argument smuggling and silent type/text corruption on the new frontdoor model; also closes the 'What is' chat-template vector verified in intake-3182.",
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "execution_conditions": "Offline non-inference scanner/unit-test work; stack-lifecycle-program is launch-only frozen (dispatch-stack-lifecycle-program hold) but boxes are allowed.",
      "closure_basis": "Immediate bounded work retained as P2 (SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1); live serving activation gated on acceptance criteria."
    },
    "P3": {
      "project_objective": "Measure Qwen4-35B-A3B Q8_0 on MI210 with host-mmapped PLE (21.8 GB) and on 4x24T CPU, audit the anomalous ggml-org Q8_0 KLD (0.0359) against BF16, and measure built-in MTP acceptance before any DFlash2 investment.",
      "implementation_ref": "epyc-orchestrator@ab2f9aa src/routing/gpu_concurrency_admission.py:L328-405 (frontdoor_mi210_vram Qwen3.6-35B-A3B-MTP-Q8_0 baselines); epyc-llama@32a68f0 common/speculative.cpp:L46 (draft-mtp), src/models/qwen4exp.cpp:L120,L455-457 (MTP head).",
      "gap": "No same-era Qwen4 numbers exist on our hardware; PLE is 21.8 GB (Q8_0/Q6_K) / 14.1 GB (Q4_K_M), not 11.5 GB, so Q8_0 59.4 GB minus host-mmapped PLE = 37.6 GB resident + 2.02 GB MTP (~39.6 GB) leaves ~24 GiB HBM spare; ggml-org's own Q8_0 KLD 0.0359 is anomalously high and unaudited.",
      "operational_change": "Bounded bring-up on the P1 build: MI210 Q8_0 with --ple host mmap at np=1/4/8 and d1k/d32k, CPU 4x24T Q8_0 then Q4_K_M, BF16-reference KLD on a fixed corpus, and built-in MTP acceptance (AL) per depth.",
      "benefit_direction": "Produces the evidence P4 needs for a lineup swap and decides whether the ~24 GiB spare HBM buys 1M single-seq or np=4..8 concurrency; prevents shipping a mis-quantized Q8_0.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Inference packet: S1 MI210 slot + S2 CPU slot, same-era preflight_membw.sh; gated on P1 build and P2 fixtures; no production lineup change.",
      "closure_basis": "Immediate bounded work retained as P3 (QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1); live serving activation gated on acceptance criteria."
    },
    "P4": {
      "project_objective": "Prepare (not apply) the 14-file Qwen3.6-35B-A3B-MTP-Q8_0 -> Qwen4-35B-A3B swap package for frontdoor :8070 and its aliases plus dashboards, gated on P3 evidence and P2 fixtures.",
      "implementation_ref": "epyc-orchestrator@ab2f9aa stack_templates/default.yaml:L91; orchestration/stack_topology.yaml:L80-81,L141; orchestration/launch_manifest.yaml:L72-76,L346; orchestration/routing_classifier_manifest.yaml:L24; src/routing/role_model_composition.py:L47; src/routing/lrc1_routing_policy.py:L100,L108-112,L1605; src/routing/gpu_concurrency_admission.py:L328-405.",
      "gap": "Operator steering (seq 1) names the live 35B-A3B slot Qwen3.6-35B-A3B-MTP-Q8_0 (frontdoor CPU :8070 plus worker_general/worker_math/toolrunner/worker_explore aliases) as the swap target; the model id is hard-coded across 14 orchestrator files (default.yaml, stack_topology.yaml, launch_manifest.yaml, model_registry.yaml, model_descriptors.yaml, derived/stack_priors.yaml, routing_classifier_manifest.yaml, gpu_shadow_lane_np_ceiling.yaml, gpu_shadow_lane_tenancy.yaml, autopilot_speed_ceilings.yaml, public_benchmarks.yaml, role_model_composition.py, lrc1_routing_policy.py, gpu_concurrency_admission.py).",
      "operational_change": "Single-source swap package via the stack lifecycle pipeline: one diff per file, new model id/artifact path/template SHA, measured ceilings from P3 replacing Qwen3.6 numbers, dashboards re-pointed, and a rollback package.",
      "benefit_direction": "Makes the operator's top-priority lineup swap a one-step reviewed apply once P3 passes, with no stale Qwen3.6 numbers left in admission or ceilings.",
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "execution_conditions": "Non-inference package authoring only; dispatch-stack-lifecycle-program hold means apply/launch requires operator; gated on P3 and P2.",
      "closure_basis": "Immediate bounded work retained as P4 (QWEN4-35B-LINEUP-SWAP-PACKAGE-1); live serving activation gated on acceptance criteria."
    },
    "P5": {
      "project_objective": "Offline-audit the RadixArk Qwen4 DFlash2 drafter config for a GGUF port and fold budget/curve-aware depth-control lessons (CurveK, Nightjar, AdaEDL, DSDE, BASS, Budget-Decides-Drafter, HeadStart) into the existing SpecFit controller spec.",
      "implementation_ref": "epyc-llama@32a68f0 common/speculative.cpp:L42-53 (mtp/dflash/dspark/tree types), L1360 (DFlash2), L1381-1385 (SpecFit); SpecForge dflash2.py (intake-3495, draft width tied to target lm_head).",
      "gap": "RadixArk/Qwen4-35B-A3B-Dflash2 AL=4.354 is measured on GB300 NVFP4 only (~9% above the built-in MTP ceiling 4.0) and dflash2.py ties draft width to the target lm_head, blocking zero-adapter NarrowSpec (intake-2725) width folding; our SpecFit controller lacks batch-throughput-curve and early-exit inputs.",
      "operational_change": "Config/weight-layout audit of the RadixArk drafter vs our DFlash2 loader (no port yet) + SpecFit controller spec extended with throughput-curve (CurveK), adaptive draft-length (Nightjar/AdaEDL/DSDE KLD stability) and batch-size (BASS, Synergy) inputs, all offline.",
      "benefit_direction": "Decides whether a DFlash2 GGUF port is worth M1 investment once P3 measures built-in MTP, and gives SpecFit a cost-curve-aware depth policy for np>1.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Offline non-inference audit and controller simulation over retained traces; no runtime change.",
      "closure_basis": "Immediate bounded work retained as P5 (INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1); live serving activation gated on acceptance criteria."
    },
    "P6": {
      "project_objective": "Port fa4-amd CU-aware split-KV decode + AOT cache validation and MiniMax-M4 speculative online-softmax skip (top-1 block moved to position 0) to gfx90a wave64, folding transferable Strata route_and_plan / shexp-concat ideas.",
      "implementation_ref": "epyc-llama@32a68f0 ggml/src/ggml-cuda/fattn.cu:L676,L1180,L1761 (QSA src5/src6); ggml/src/ggml-hip/CMakeLists.txt:L92; src/models/qwen4exp.cpp:L685-689 (QSA); Strata@3c7556d8 route_and_plan_256x8.",
      "gap": "Our DS41/QSA indexers do not emit descending-score blocks, but MiniMax-M4's speculative online softmax skip only needs the top-1 block at position 0; fa4-amd CU-aware split-KV decode + AOT cache validation exist for AMD but are untested on gfx90a wave64; Strata route_and_plan_256x8 fused router+planner and ffn_gate_inp_shexp concat (QFUSE/Q8_INPLACE/LFUSE) are CUDA-only.",
      "operational_change": "gfx90a split-KV decode with CU-aware split selection and AOT cache validation, top-1-first block reorder enabling online-softmax skip in the QSA path, and a HIP fused 256x8 router+planner / shexp-gate concat prototype, each under AK op-correctness gates.",
      "benefit_direction": "Targets long-context decode attention and MoE routing overhead on MI210 for Qwen4 and DS41 without lossy changes.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Non-inference kernel authoring + op-correctness unit tests; timed MI210 A/Bs are targeted A/Bs permitted under op-ak-hold; no daemon relaunch.",
      "closure_basis": "Immediate bounded work retained as P6 (MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1); live serving activation gated on acceptance criteria."
    },
    "P7": {
      "project_objective": "Test paged-kv #70's x86 long-context FA recovery (software prefetch + head-major KV layout) on Zen 5 CPU flash-attention, plus the CPU half of the Strata shexp-gate concat.",
      "implementation_ref": "epyc-llama@32a68f0 ggml/src/ggml-cpu/ops.cpp:L11603 (one_chunk FA), L12111 (tiled FA), L12651-12672 (sparse top-k), L15918-16022 (GDN chunked + replay).",
      "gap": "No paged KV path exists in our CPU FA (ops.cpp:L11603/L12111); paged-kv #70 (intake-3449) recovers x86 long-context FA cost via prefetch + head-major layout but is unmeasured on AVX-512 Zen 5 NPS4.",
      "operational_change": "Microbench prefetch distance and head-major KV layout in the tiled CPU FA path at d32k/d64k on 24T/48T/96T, plus fused shexp-gate concat in the CPU MoE gate.",
      "benefit_direction": "Targets CPU long-context decode attention cost for Qwen4 / Qwen3.6 frontdoor on DDR5-5600 without changing numerics.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "Non-inference code + isolated microbench on S2 spare cores with preflight_membw.sh; E2E only on an S2 CPU slot.",
      "closure_basis": "Immediate bounded work retained as P7 (CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1); live serving activation gated on acceptance criteria."
    },
    "P8": {
      "project_objective": "Adopt TensorLean bounds/boundary-condition and TensorRace data-race lessons as cheap AK correctness canaries (edge shapes, tail tiles, LDS race probes) without adopting the formal toolchains.",
      "implementation_ref": "epyc-llama@32a68f0 tests/test-backend-ops.cpp:L10596-10601; handoffs/active/autokernel-akx-program.md:L25 (cross-workload keep gate track).",
      "gap": "AK op-correctness runs mostly nominal shapes; TensorLean (intake-3453) and TensorRace (intake-3462) show production GPU kernels fail at boundary shapes and on LDS/shared-memory races that nominal tests miss.",
      "operational_change": "Add boundary-shape (tail tiles, ne not multiple of tile, zero-length) and race-probe (repeat-run nondeterminism, LDS barrier stress) canaries to the AK keep gate for HIP and CPU kernels.",
      "benefit_direction": "Catches silent boundary/race bugs in new P6/P7 kernels before keep decisions.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Non-inference test authoring; canaries are correctness gates allowed under op-ak-hold.",
      "closure_basis": "Immediate bounded work retained as P8 (AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1); live serving activation gated on acceptance criteria."
    },
    "P9": {
      "project_objective": "Establish a hybrid FTS5 + dense + reranker raw-log retrieval baseline with explicit tombstone/dependency rows and a patched local agent-memory-benchmarks + MEME runner before any Mem-inf / EvoEmbedding investment.",
      "implementation_ref": "epyc-orchestrator@ab2f9aa orchestration/repl_memory/strategy_store.py (SQLite FTS5 + FAISS mirrors), orchestration/repl_memory/faiss_store.py.",
      "gap": "strategy_store.py already has FTS5 + FAISS mirrors but no fused hybrid+reranker path; Naive RAG (intake-3488) won 6/7 settings with dense+reranker; Storage Is Not Memory (intake-3489) shows BM25 alone 80.45% trails dense 86.17%; MEME (intake-3501) shows all 6 memory systems fail Deletion/Cascade/Absence (3% Cascade, 2% Absence, BM25 0.27 Deletion); we have no deletion/cascade semantics or local benchmark runner.",
      "operational_change": "Hybrid FTS5+dense+reranker retrieval over raw logs, tombstone and dependency rows for deletion/cascade, and a patched local agent-memory-benchmarks (intake-3443/3487, Clavia patches intake-3500) + MEME (intake-3501/3510) runner on local models.",
      "benefit_direction": "Gives memory work a measured floor and closes the deletion/cascade/absence failure class before buying heavier memory systems; Hatchery verified DolphinBench/LongMemEval/CL-Bench results only (intake-3442 anchor 5 'no' row not cited).",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Non-inference code + offline evals using already-served local models off-peak; no new model servers.",
      "closure_basis": "Immediate bounded work retained as P9 (MEMRL-RAW-LOG-HYBRID-FTS5-AND-MEME-EVAL-1); live serving activation gated on acceptance criteria."
    },
    "P10": {
      "project_objective": "Offline A/B of standalone spherical NumpyEmeans vs Euclidean MiniBatchKMeans(seed=42, batch=256) in routing_graph.py, keeping BGE-large and embeddinggemma2 embedders unchanged.",
      "implementation_ref": "epyc-orchestrator@ab2f9aa orchestration/repl_memory/routing_graph.py:L252-320 (MiniBatchKMeans seed=42 batch=256); orchestration/routing_classifier_manifest.yaml:L12-18 (embeddinggemma2 256d).",
      "gap": "intake-3441 code audit overturned two intake-3271 claims: faiss contrib/e_means ships spherical (e_means_spherical.py) and Triton/PyTorch/NumPy CPU backends, but orchestrator faiss-cpu 1.13.2 lacks its C++ bindings and MI210 falls back to slow FP32 PyTorch; routing_graph.py clusters with Euclidean MiniBatchKMeans while retrieval uses IndexFlatIP (cosine).",
      "operational_change": "Vendor the standalone NumpyEmeans spherical path and A/B it against MiniBatchKMeans on the routing graph clustering with identical embeddings; no embedder change, no IVF.",
      "benefit_direction": "Only potential win is cosine-objective alignment with IndexFlatIP (no speed win at k<=20); IVF training pays off only above ~10^6-10^7 vectors.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Offline non-inference routing replay; no live routing change.",
      "closure_basis": "Immediate bounded work retained as P10 (ROUTING-EMEANS-SPHERICAL-AB-1); live serving activation gated on acceptance criteria."
    },
    "P11": {
      "project_objective": "Add a per-task harness cost ledger and A/B a 2,000-token tool-output cap on our coding-agent harness.",
      "implementation_ref": "handoffs/active/context-and-token-economy.md:L319 (## Track: tool-output-compression).",
      "gap": "HarnessTax (intake-3458) found a 2,000-token tool-output cap cut cost 14-26% with zero detectable success drop; Prompt-Induced Waste (intake-3491) attributes waste to reasoning/effort/harness design; we have no per-task token-cost ledger to measure either.",
      "operational_change": "Per-task ledger of prompt/tool-output/reasoning tokens and a capped-vs-uncapped tool-output A/B on a fixed coding task set.",
      "benefit_direction": "Measures and likely reduces token cost without success loss.",
      "owner": "handoffs/active/context-and-token-economy.md",
      "execution_conditions": "Non-inference harness code; the A/B uses already-served models off-peak.",
      "closure_basis": "Immediate bounded work retained as P11 (HARNESS-COST-LEDGER-AND-TOOLCAP-AB-1); live serving activation gated on acceptance criteria."
    },
    "P12": {
      "project_objective": "Require multi-seed pass@k reporting and a behavior taxonomy for coding-agent evals in the eval tower.",
      "implementation_ref": "handoffs/active/eval-tower-program.md:L273 (## Track: scoring-infra-standardization), L382 (EV-33 bwrap [x]).",
      "gap": "Small-model RLVR (intake-3459) shows single-seed pass@1 hides a 52 pp spread and 22/30 pass@64 regressions below base; Beyond Resolution Rates (intake-3469) shows behavioral drivers matter beyond resolution rate; our scorers report single-seed pass@1.",
      "operational_change": "Multi-seed (>=3) pass@1 with spread and pass@k reporting plus a behavior-taxonomy tag set in the scoring infra.",
      "benefit_direction": "Prevents promoting models/checkpoints on seed noise or hidden pass@k regressions.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Non-inference scorer/report changes; reuse existing eval outputs where possible.",
      "closure_basis": "Immediate bounded work retained as P12 (EV-RLVR-MULTISEED-AND-BEHAVIOR-TAXONOMY-1); live serving activation gated on acceptance criteria."
    },
    "M1": {
      "project_objective": "Monitor DFlash2 GGUF port, DSpine2 / SpecForge drafter training and GTO / LK-loss / VSD draft-training methods",
      "implementation_ref": "intake-3439; intake-3440; intake-3464; intake-3479; intake-3480; intake-3481; intake-3496; intake-3497; intake-3507; intake-3508; intake-3509 (dive-verified sources; see plan section)",
      "gap": "Dormant: built-in Qwen4 MTP must be measured first (P3); DFlash2 AL 4.354 is GB300 NVFP4-only and ~9% above built-in MTP ceiling 4.0; drafter training needs GPU-hours we do not schedule speculatively.",
      "operational_change": "None now; Open ONLY if P3 built-in MTP AL leaves material headroom below RadixArk AL 4.354 AND P5 finds a loader-compatible drafter layout.",
      "benefit_direction": "Avoids speculative investment until the stated trigger fires.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "No execution; dormant/closed posture with no checkbox.",
      "closure_basis": "Dormant: built-in Qwen4 MTP must be measured first (P3); DFlash2 AL 4.354 is GB300 NVFP4-only and ~9% above built-in MTP ceiling 4.0; drafter training needs GPU-hours we do not schedule speculatively."
    },
    "M2": {
      "project_objective": "Monitor HiSparse GPU-as-Cache hierarchical sparse KV, XPool, UlaCache, JigSLO and GPU multitasking",
      "implementation_ref": "intake-3452; intake-3477; intake-3478; intake-3483; intake-3498 (dive-verified sources; see plan section)",
      "gap": "Dormant: XPool's 3.44x assumes G≈C; on our G<<C box (64 GiB HBM vs 1,152 GiB DDR5) HiSparse GPU-as-Cache is the right topology; no current served model exceeds HBM KV.",
      "operational_change": "None now; Open ONLY when a sparse-attention model is served on MI210 with KV exceeding HBM, using HiSparse (existing SGLang HIP kernel) topology first.",
      "benefit_direction": "Avoids speculative investment until the stated trigger fires.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "No execution; dormant/closed posture with no checkbox.",
      "closure_basis": "Dormant: XPool's 3.44x assumes G≈C; on our G<<C box (64 GiB HBM vs 1,152 GiB DDR5) HiSparse GPU-as-Cache is the right topology; no current served model exceeds HBM KV."
    },
    "M3": {
      "project_objective": "Monitor SAW-INT4 plain-INT4 KV cache as the MI210 low-bit KV reference",
      "implementation_ref": "intake-3451; intake-3476; intake-3494; intake-3506 (dive-verified sources; see plan section)",
      "gap": "Dormant: SAW-INT4 (intake-3476/3494) is the plain-INT4 MI210-compatible reference but warns of a 32.7 -> 14.7 tok/s per-request drop; Dovetail FP4 KV needs FP8 MMA absent on MI210 (K1).",
      "operational_change": "None now; Open ONLY if P3 shows KV capacity, not weights, limits MI210 np/ctx for Qwen4, and only with a per-request latency guard.",
      "benefit_direction": "Avoids speculative investment until the stated trigger fires.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "No execution; dormant/closed posture with no checkbox.",
      "closure_basis": "Dormant: SAW-INT4 (intake-3476/3494) is the plain-INT4 MI210-compatible reference but warns of a 32.7 -> 14.7 tok/s per-request drop; Dovetail FP4 KV needs FP8 MMA absent on MI210 (K1)."
    },
    "M4": {
      "project_objective": "Monitor e-means-trained PQ/VQ codebooks compressing the Qwen4 PLE table",
      "implementation_ref": "intake-3441; intake-3431 (dive-verified sources; see plan section)",
      "gap": "Dormant: e-means cannot replace learned token embeddings; at most it trains offline PQ/VQ codebooks for the 10M x 2048 PLE table (~16x residency saving, not a decode speedup); PLE is host-mmapped so HBM is not the constraint.",
      "operational_change": "None now; Open ONLY if host PLE residency (21.8 GB Q8_0) becomes a binding constraint AND a BF16 KLD gate plus a new llama.cpp PQ gather op are scoped.",
      "benefit_direction": "Avoids speculative investment until the stated trigger fires.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "No execution; dormant/closed posture with no checkbox.",
      "closure_basis": "Dormant: e-means cannot replace learned token embeddings; at most it trains offline PQ/VQ codebooks for the 10M x 2048 PLE table (~16x residency saving, not a decode speedup); PLE is host-mmapped so HBM is not the constraint."
    },
    "M5": {
      "project_objective": "Monitor Looped DeepSeek-V4.1 recurrent checkpoints and EXL3/STQ/MXFP4 loop trainer",
      "implementation_ref": "intake-3445; intake-3446; intake-3490 (dive-verified sources; see plan section)",
      "gap": "Dormant: 75.8% -> 84.8% is 3/33 problems (McNemar p=0.25, not significant) with a DeepInfra-vs-vLLM baseline confound and @300/@250 checkpoint cherry-picking; the eval kit is banned (K3).",
      "operational_change": "None now; Open ONLY if an independent, same-harness, multi-seed replication shows a statistically significant gain over the same DS41 baseline.",
      "benefit_direction": "Avoids speculative investment until the stated trigger fires.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "No execution; dormant/closed posture with no checkbox.",
      "closure_basis": "Dormant: 75.8% -> 84.8% is 3/33 problems (McNemar p=0.25, not significant) with a DeepInfra-vs-vLLM baseline confound and @300/@250 checkpoint cherry-picking; the eval kit is banned (K3)."
    },
    "M6": {
      "project_objective": "Monitor Mem-inf test-time evolving memory embeddings, EvoEmbedding and LMEB",
      "implementation_ref": "intake-3457; intake-3467; intake-3468 (dive-verified sources; see plan section)",
      "gap": "Dormant: Mem-inf reaches 87.9% on matched LoCoMo (not 95.0%) and EvoEmbedding encodes 5.8x slower; P9 baseline first.",
      "operational_change": "None now; Open ONLY if P9's hybrid FTS5+dense+reranker baseline leaves a stated gap on our local runner.",
      "benefit_direction": "Avoids speculative investment until the stated trigger fires.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "No execution; dormant/closed posture with no checkbox.",
      "closure_basis": "Dormant: Mem-inf reaches 87.9% on matched LoCoMo (not 95.0%) and EvoEmbedding encodes 5.8x slower; P9 baseline first."
    },
    "K1": {
      "project_objective": "Record Declined: Dovetail FP8-MMA FP4 KV on MI210 and unreproducible Strata throughput / draft-vocab claims as knowledge-only / declined",
      "implementation_ref": "intake-3436; intake-3451 (dive-verified sources; see plan section)",
      "gap": "Closed: Dovetail requires FP8 MMA that gfx90a lacks; Strata 279.6/319.6 tok/s numbers are unreproducible and the README draft-vocab pack claim was overturned by code audit (reduced EN 40.5K draft vocab would need per-slice code/non-English acceptance gates). Transferable Strata kernels are folded into P6/P7.",
      "operational_change": "None now; closed without checkbox.",
      "benefit_direction": "Records verified negative/erratum knowledge so it is not re-litigated.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "No execution; dormant/closed posture with no checkbox.",
      "closure_basis": "Closed: Dovetail requires FP8 MMA that gfx90a lacks; Strata 279.6/319.6 tok/s numbers are unreproducible and the README draft-vocab pack claim was overturned by code audit (reduced EN 40.5K draft vocab would need per-slice code/non-English acceptance gates). Transferable Strata kernels are folded into P6/P7."
    },
    "K2": {
      "project_objective": "Record Superseded: filesystem-memory benchmark, Factory Router and TrueMemory as knowledge-only / declined",
      "implementation_ref": "intake-3444; intake-3448; intake-3502; intake-3511; intake-3512 (dive-verified sources; see plan section)",
      "gap": "Closed: Factory Router is product documentation without a reproducible routing method beyond our existing LRC1 policy; filesystem-memory and TrueMemory claims are subsumed by P9's hybrid baseline and MEME deletion/cascade evaluation.",
      "operational_change": "None now; closed without checkbox.",
      "benefit_direction": "Records verified negative/erratum knowledge so it is not re-litigated.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "No execution; dormant/closed posture with no checkbox.",
      "closure_basis": "Closed: Factory Router is product documentation without a reproducible routing method beyond our existing LRC1 policy; filesystem-memory and TrueMemory claims are subsumed by P9's hybrid baseline and MEME deletion/cascade evaluation."
    },
    "K3": {
      "project_objective": "Record Security quarantine: dsv41-loop-eval kit banned; SlowMist fake-Qwen report unverified as knowledge-only / declined",
      "implementation_ref": "intake-3447; intake-3460 (dive-verified sources; see plan section)",
      "gap": "Closed: dsv41-loop-eval has 7 security hazards and is banned from execution; intake-3460 (SlowMist) is HTTP 403 stage1-unverified and contributes zero figures; live defense rests on dive-verified intake-3182 + P2 gguf_security_gate.py/SEC-ART-4; EV-33 bwrap is already [x] at eval-tower-program.md:L382.",
      "operational_change": "None now; closed without checkbox.",
      "benefit_direction": "Records verified negative/erratum knowledge so it is not re-litigated.",
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "execution_conditions": "No execution; dormant/closed posture with no checkbox.",
      "closure_basis": "Closed: dsv41-loop-eval has 7 security hazards and is banned from execution; intake-3460 (SlowMist) is HTTP 403 stage1-unverified and contributes zero figures; live defense rests on dive-verified intake-3182 + P2 gguf_security_gate.py/SEC-ART-4; EV-33 bwrap is already [x] at eval-tower-program.md:L382."
    },
    "K4": {
      "project_objective": "Record Closed threads and errata: DSDE Table 4 CNNDM attribution and Hatchery hierarchy claim as knowledge-only / declined",
      "implementation_ref": "intake-3470; intake-3442 (dive-verified sources; see plan section)",
      "gap": "Closed: second-reader 'no' rows recorded without auto-overturn: intake-3470 Table 4 CNNDM 234% belongs to AdaEDL, not WVIR (WVIR 234% is GSM8K); intake-3442 anchor 5 defines L0 hot cache only and does not prove hierarchy implementation/evaluation.",
      "operational_change": "None now; closed without checkbox.",
      "benefit_direction": "Records verified negative/erratum knowledge so it is not re-litigated.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "No execution; dormant/closed posture with no checkbox.",
      "closure_basis": "Closed: second-reader 'no' rows recorded without auto-overturn: intake-3470 Table 4 CNNDM 234% belongs to AdaEDL, not WVIR (WVIR 234% is GSM8K); intake-3442 anchor 5 defines L0 hot cache only and does not prove hierarchy implementation/evaluation."
    }
  },
  "actionable_additions": [
    {
      "ledger_id": "L01",
      "source": "intake-3431, intake-3433, intake-3471, intake-3473, intake-3474, intake-3492, intake-3503, intake-3504",
      "action": "Make Qwen4-35B-A3B ggml-org GGUFs loadable on an experimental epyc-llama branch by syncing llama.cpp #33380 -> #33626 -> #31185 plus the upstream HIP-enabled lightning-indexer, with a transformers reference-logit oracle, without touching frozen v11.",
      "terminal_mapping": "P1 / QWEN4-35B-SYNC-ORACLE-1"
    },
    {
      "ledger_id": "L02",
      "source": "intake-3472, intake-3493, intake-3505",
      "action": "Close the five verified Qwen4 tokenizer/parser hazards and extend gguf_security_gate.py + SEC-ART-4 template pinning to the Qwen4 compat Jinja template before any Qwen4 GGUF is served.",
      "terminal_mapping": "P2 / SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1"
    },
    {
      "ledger_id": "L03",
      "source": "intake-3432, intake-3434",
      "action": "Measure Qwen4-35B-A3B Q8_0 on MI210 with host-mmapped PLE (21.8 GB) and on 4x24T CPU, audit the anomalous ggml-org Q8_0 KLD (0.0359) against BF16, and measure built-in MTP acceptance before any DFlash2 investment.",
      "terminal_mapping": "P3 / QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1"
    },
    {
      "ledger_id": "L04",
      "source": "intake-3432, intake-3434",
      "action": "Prepare (not apply) the 14-file Qwen3.6-35B-A3B-MTP-Q8_0 -> Qwen4-35B-A3B swap package for frontdoor :8070 and its aliases plus dashboards, gated on P3 evidence and P2 fixtures.",
      "terminal_mapping": "P4 / QWEN4-35B-LINEUP-SWAP-PACKAGE-1"
    },
    {
      "ledger_id": "L05",
      "source": "intake-3435, intake-3454, intake-3455, intake-3456, intake-3463, intake-3465, intake-3466, intake-3470, intake-3482, intake-3484, intake-3485, intake-3495, intake-3499, intake-2725",
      "action": "Offline-audit the RadixArk Qwen4 DFlash2 drafter config for a GGUF port and fold budget/curve-aware depth-control lessons (CurveK, Nightjar, AdaEDL, DSDE, BASS, Budget-Decides-Drafter, HeadStart) into the existing SpecFit controller spec.",
      "terminal_mapping": "P5 / INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1"
    },
    {
      "ledger_id": "L06",
      "source": "intake-3436, intake-3437, intake-3438, intake-3450, intake-3461, intake-3475",
      "action": "Port fa4-amd CU-aware split-KV decode + AOT cache validation and MiniMax-M4 speculative online-softmax skip (top-1 block moved to position 0) to gfx90a wave64, folding transferable Strata route_and_plan / shexp-concat ideas.",
      "terminal_mapping": "P6 / MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1"
    },
    {
      "ledger_id": "L07",
      "source": "intake-3449",
      "action": "Test paged-kv #70's x86 long-context FA recovery (software prefetch + head-major KV layout) on Zen 5 CPU flash-attention, plus the CPU half of the Strata shexp-gate concat.",
      "terminal_mapping": "P7 / CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1"
    },
    {
      "ledger_id": "L08",
      "source": "intake-3453, intake-3462",
      "action": "Adopt TensorLean bounds/boundary-condition and TensorRace data-race lessons as cheap AK correctness canaries (edge shapes, tail tiles, LDS race probes) without adopting the formal toolchains.",
      "terminal_mapping": "P8 / AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1"
    },
    {
      "ledger_id": "L09",
      "source": "intake-3442, intake-3443, intake-3486, intake-3487, intake-3488, intake-3489, intake-3500, intake-3501, intake-3510",
      "action": "Establish a hybrid FTS5 + dense + reranker raw-log retrieval baseline with explicit tombstone/dependency rows and a patched local agent-memory-benchmarks + MEME runner before any Mem-inf / EvoEmbedding investment.",
      "terminal_mapping": "P9 / MEMRL-RAW-LOG-HYBRID-FTS5-AND-MEME-EVAL-1"
    },
    {
      "ledger_id": "L10",
      "source": "intake-3441, intake-3271",
      "action": "Offline A/B of standalone spherical NumpyEmeans vs Euclidean MiniBatchKMeans(seed=42, batch=256) in routing_graph.py, keeping BGE-large and embeddinggemma2 embedders unchanged.",
      "terminal_mapping": "P10 / ROUTING-EMEANS-SPHERICAL-AB-1"
    },
    {
      "ledger_id": "L11",
      "source": "intake-3458, intake-3491",
      "action": "Add a per-task harness cost ledger and A/B a 2,000-token tool-output cap on our coding-agent harness.",
      "terminal_mapping": "P11 / HARNESS-COST-LEDGER-AND-TOOLCAP-AB-1"
    },
    {
      "ledger_id": "L12",
      "source": "intake-3459, intake-3469",
      "action": "Require multi-seed pass@k reporting and a behavior taxonomy for coding-agent evals in the eval tower.",
      "terminal_mapping": "P12 / EV-RLVR-MULTISEED-AND-BEHAVIOR-TAXONOMY-1"
    },
    {
      "ledger_id": "L13",
      "source": "intake-3439, intake-3440, intake-3464, intake-3479, intake-3480, intake-3481, intake-3496, intake-3497, intake-3507, intake-3508, intake-3509",
      "action": "Monitor DFlash2 GGUF port, DSpine2 / SpecForge drafter training and GTO / LK-loss / VSD draft-training methods",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "L14",
      "source": "intake-3452, intake-3477, intake-3478, intake-3483, intake-3498",
      "action": "Monitor HiSparse GPU-as-Cache hierarchical sparse KV, XPool, UlaCache, JigSLO and GPU multitasking",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "L15",
      "source": "intake-3451, intake-3476, intake-3494, intake-3506",
      "action": "Monitor SAW-INT4 plain-INT4 KV cache as the MI210 low-bit KV reference",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "L16",
      "source": "intake-3441, intake-3431",
      "action": "Monitor e-means-trained PQ/VQ codebooks compressing the Qwen4 PLE table",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "L17",
      "source": "intake-3445, intake-3446, intake-3490",
      "action": "Monitor Looped DeepSeek-V4.1 recurrent checkpoints and EXL3/STQ/MXFP4 loop trainer",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "L18",
      "source": "intake-3457, intake-3467, intake-3468",
      "action": "Monitor Mem-inf test-time evolving memory embeddings, EvoEmbedding and LMEB",
      "terminal_mapping": "M6"
    },
    {
      "ledger_id": "L19",
      "source": "intake-3436, intake-3451",
      "action": "Record Declined: Dovetail FP8-MMA FP4 KV on MI210 and unreproducible Strata throughput / draft-vocab claims as knowledge-only / declined",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "L20",
      "source": "intake-3444, intake-3448, intake-3502, intake-3511, intake-3512",
      "action": "Record Superseded: filesystem-memory benchmark, Factory Router and TrueMemory as knowledge-only / declined",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "L21",
      "source": "intake-3447, intake-3460",
      "action": "Record Security quarantine: dsv41-loop-eval kit banned; SlowMist fake-Qwen report unverified as knowledge-only / declined",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "L22",
      "source": "intake-3470, intake-3442",
      "action": "Record Closed threads and errata: DSDE Table 4 CNNDM attribution and Hatchery hierarchy claim as knowledge-only / declined",
      "terminal_mapping": "K4"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Scope: Dec 4 morning brief. The operator requested Qwen4-35B-A3B as TOP PRIORITY, to replace the 35B-A3B slot in lineups and dashboards. The clones show no 'qwen-3.8-35b-a3b' anywhere; the live 35B-A3B slot is Qwen3.6-35B-A3B-MTP-Q8_0 (frontdoor CPU :8070 plus aliases), so treat that as the swap target. The operator also requested NarrowSpec (also used by the graphene-root side quest), e-means, Hatchery, Letta, Looped DeepSeek-V4.1, fa4-amd, DSpine2, MiniMax-M4 and Factory Router. Operator steering covers items 1-19 (Qwen4-35B-A3B Q8_0 w/ host-mmapped PLE + later Q4_K_M on 4x24T CPU + RadixArk DFlash2 + SEC-ART-4 template pin; MiniMax-M4 speculative online softmax + lookahead indexer; Strata qwen4-opt; fa4-amd + follow-up to share MI210 results with @stablequan if keep; llm.asm #107; SiblingAttention; Dovetail FP4 KV; XPool; TensorLean; Qwen4 lineup swap; NarrowSpec; DSpine2; Budget/HeadStart/CurveK; Hatchery/Letta/Mem-inf; e-means explicit answers on (a) project embedders/clustering and (b) LLM token embeddings/PLE compression; Looped DS41; Factory Router; HarnessTax/RLVR; SlowMist fake-Qwen GGUF). Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps. While you can use a cheap subagent to WRITE the Stage 3 plan, your main thread should use its reasoning power to digest, guide, and construct it.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Qwen4-35B-A3B made top priority: load path P1, token/parser safety P2, MI210/CPU bring-up + BF16 KLD + built-in MTP P3, 14-file Qwen3.6-35B-A3B-MTP-Q8_0 swap package P4, DFlash2 audit P5 (M1 port gated); remaining items routed to P6-P12, M1-M6, K1-K4 incl. explicit e-means (a)/(b) answers (P10/M4), @stablequan manual follow-up (P6), SlowMist quarantine (K3). Four Stage-2 sweeps auto-accepted and capped at 4.",
      "ts": "2026-12-04T11:19:37Z"
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "A colleague of mine working with NVIDIA cards said he did the followign to squeeze even more performance from the Qwen4-35b-a3b model:\n\nWhat I patched in Strata (v0.2.25 + PR #7774) on branch qwen4-opt:\n\n1. Fused the 256x8 MoE router and resident expert planner into one CUDA kernel (route_and_plan_256x8, since the fast path previously only handled 512x10).\n2. Enabled QFUSE, Q8_INPLACE, and LFUSE on sm_86, plus Gated DeltaNet and native_bf16 kernel optimizations.\n3. Packed native Qwen4 MTP (Q4_0 experts + 40.5K EN draft vocab) and wired CPU strata-vision.\n\nUD-IQ4_NL also fits 256K q4_0 KV + MTP + Vision on one 3090 (23,708 MiB) at 279.6 tok/s decode. Fork and launch command in the reply below.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Strata@3c7556d8 qwen4-opt verified: route_and_plan_256x8 fused router+planner and ffn_gate_inp_shexp concat (QFUSE/Q8_INPLACE/LFUSE) transfer as modest MI210 (P6) and CPU (P7) levers; 279.6/319.6 tok/s numbers are unreproducible and the draft-vocab pack claim was overturned by code audit (K1).",
      "ts": "2026-12-04T11:25:18Z"
    }
  ],
  "opportunity_scan": [
    {
      "scan_id": "S01",
      "source_ref": "intake-3431, intake-3433, intake-3471, intake-3473, intake-3474, intake-3492, intake-3503, intake-3504",
      "implementation_ref": "epyc-llama@32a68f0 src/models/qwen4exp.cpp:L107 (only case 48), L159 (unguarded n_expert_used divide), L211 (2D {k,hc_dim} PLE conv), L1270-1271 (MoE-only assert); src/llama-vocab.cpp:L2218 (no 'qwen4' pre-tokenizer alias); ggml/src/ggml-cuda/lightning-indexer.cu:L6-237,L468-488 (!GGML_USE_HIP fallback); tests/test-backend-ops.cpp:L10596-10601 (test_qsa_sparse_attn).",
      "mechanism": "QWEN4-35B-SYNC-ORACLE-1 — Make Qwen4-35B-A3B ggml-org GGUFs loadable on an experimental epyc-llama branch by syncing llama.cpp #33380 -> #33626 -> #31185 plus the upstream HIP-enabled lightning-indexer, with a transformers reference-logit oracle, without touching frozen v11.",
      "consumer": "handoffs/active/model-evaluation-queue.md (qwen-mtp-llamacpp-port)",
      "application": "Ordered sync #33380 -> #33626 -> #31185 + upstream HIP lightning-indexer on an experimental branch off production-consolidated-v11, retaining 2D Flash-Next GGUF loadability, plus a transformers modeling_qwen4_exp.py / masking_utils.py reference-logit oracle on fixed prompts.",
      "disposition": "actionable",
      "ledger_ids": [
        "L01"
      ],
      "basis": "Unblocks every downstream Qwen4 packet (P3/P4/P5) with a load-and-logit-correct build while keeping existing Qwen3.8-Flash-Next 2D-PLE GGUFs loadable."
    },
    {
      "scan_id": "S02",
      "source_ref": "intake-3472, intake-3493, intake-3505",
      "implementation_ref": "epyc-root@5c00afcea scripts/utils/gguf_security_gate.py:L81-82 (gate 1.0.0, receipt gguf-security-scan-receipt/1), L2791 (template analysis), L3493 (verdict), L4232-4233 (--require-base fail-closed); handoffs/active/stack-lifecycle-program.md:L175 (SEC-ART-4 open).",
      "mechanism": "SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1 — Close the five verified Qwen4 tokenizer/parser hazards and extend gguf_security_gate.py + SEC-ART-4 template pinning to the Qwen4 compat Jinja template before any Qwen4 GGUF is served.",
      "consumer": "handoffs/active/stack-lifecycle-program.md (model-artifact-integrity)",
      "application": "Add a Qwen4 token/parser conformance suite and gguf_security_gate.py template rules (control-token injection, unescaped tool-arg closers, schema-typed argument parsing, inter-call text retention, allow_special=False default) and bind the Qwen4 template SHA into the SEC-ART-4 served_template_sha256 pin.",
      "disposition": "actionable",
      "ledger_ids": [
        "L02"
      ],
      "basis": "Prevents user-text control-token injection, tool-call argument smuggling and silent type/text corruption on the new frontdoor model; also closes the 'What is' chat-template vector verified in intake-3182."
    },
    {
      "scan_id": "S03",
      "source_ref": "intake-3432, intake-3434",
      "implementation_ref": "epyc-orchestrator@ab2f9aa src/routing/gpu_concurrency_admission.py:L328-405 (frontdoor_mi210_vram Qwen3.6-35B-A3B-MTP-Q8_0 baselines); epyc-llama@32a68f0 common/speculative.cpp:L46 (draft-mtp), src/models/qwen4exp.cpp:L120,L455-457 (MTP head).",
      "mechanism": "QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 — Measure Qwen4-35B-A3B Q8_0 on MI210 with host-mmapped PLE (21.8 GB) and on 4x24T CPU, audit the anomalous ggml-org Q8_0 KLD (0.0359) against BF16, and measure built-in MTP acceptance before any DFlash2 investment.",
      "consumer": "handoffs/active/model-evaluation-queue.md (model-evaluation-queue)",
      "application": "Bounded bring-up on the P1 build: MI210 Q8_0 with --ple host mmap at np=1/4/8 and d1k/d32k, CPU 4x24T Q8_0 then Q4_K_M, BF16-reference KLD on a fixed corpus, and built-in MTP acceptance (AL) per depth.",
      "disposition": "actionable",
      "ledger_ids": [
        "L03"
      ],
      "basis": "Produces the evidence P4 needs for a lineup swap and decides whether the ~24 GiB spare HBM buys 1M single-seq or np=4..8 concurrency; prevents shipping a mis-quantized Q8_0."
    },
    {
      "scan_id": "S04",
      "source_ref": "intake-3432, intake-3434",
      "implementation_ref": "epyc-orchestrator@ab2f9aa stack_templates/default.yaml:L91; orchestration/stack_topology.yaml:L80-81,L141; orchestration/launch_manifest.yaml:L72-76,L346; orchestration/routing_classifier_manifest.yaml:L24; src/routing/role_model_composition.py:L47; src/routing/lrc1_routing_policy.py:L100,L108-112,L1605; src/routing/gpu_concurrency_admission.py:L328-405.",
      "mechanism": "QWEN4-35B-LINEUP-SWAP-PACKAGE-1 — Prepare (not apply) the 14-file Qwen3.6-35B-A3B-MTP-Q8_0 -> Qwen4-35B-A3B swap package for frontdoor :8070 and its aliases plus dashboards, gated on P3 evidence and P2 fixtures.",
      "consumer": "handoffs/active/stack-lifecycle-program.md (model-stack-single-source-update-pipeline)",
      "application": "Single-source swap package via the stack lifecycle pipeline: one diff per file, new model id/artifact path/template SHA, measured ceilings from P3 replacing Qwen3.6 numbers, dashboards re-pointed, and a rollback package.",
      "disposition": "actionable",
      "ledger_ids": [
        "L04"
      ],
      "basis": "Makes the operator's top-priority lineup swap a one-step reviewed apply once P3 passes, with no stale Qwen3.6 numbers left in admission or ceilings."
    },
    {
      "scan_id": "S05",
      "source_ref": "intake-3435, intake-3454, intake-3455, intake-3456, intake-3463, intake-3465, intake-3466, intake-3470, intake-3482, intake-3484, intake-3485, intake-3495, intake-3499, intake-2725",
      "implementation_ref": "epyc-llama@32a68f0 common/speculative.cpp:L42-53 (mtp/dflash/dspark/tree types), L1360 (DFlash2), L1381-1385 (SpecFit); SpecForge dflash2.py (intake-3495, draft width tied to target lm_head).",
      "mechanism": "INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1 — Offline-audit the RadixArk Qwen4 DFlash2 drafter config for a GGUF port and fold budget/curve-aware depth-control lessons (CurveK, Nightjar, AdaEDL, DSDE, BASS, Budget-Decides-Drafter, HeadStart) into the existing SpecFit controller spec.",
      "consumer": "handoffs/active/speculative-decoding.md (dflash2-block-drafter-experimental-build)",
      "application": "Config/weight-layout audit of the RadixArk drafter vs our DFlash2 loader (no port yet) + SpecFit controller spec extended with throughput-curve (CurveK), adaptive draft-length (Nightjar/AdaEDL/DSDE KLD stability) and batch-size (BASS, Synergy) inputs, all offline.",
      "disposition": "actionable",
      "ledger_ids": [
        "L05"
      ],
      "basis": "Decides whether a DFlash2 GGUF port is worth M1 investment once P3 measures built-in MTP, and gives SpecFit a cost-curve-aware depth policy for np>1."
    },
    {
      "scan_id": "S06",
      "source_ref": "intake-3436, intake-3437, intake-3438, intake-3450, intake-3461, intake-3475",
      "implementation_ref": "epyc-llama@32a68f0 ggml/src/ggml-cuda/fattn.cu:L676,L1180,L1761 (QSA src5/src6); ggml/src/ggml-hip/CMakeLists.txt:L92; src/models/qwen4exp.cpp:L685-689 (QSA); Strata@3c7556d8 route_and_plan_256x8.",
      "mechanism": "MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1 — Port fa4-amd CU-aware split-KV decode + AOT cache validation and MiniMax-M4 speculative online-softmax skip (top-1 block moved to position 0) to gfx90a wave64, folding transferable Strata route_and_plan / shexp-concat ideas.",
      "consumer": "handoffs/active/autokernel-akx-program.md (autokernel-all-devices-all-dimensions)",
      "application": "gfx90a split-KV decode with CU-aware split selection and AOT cache validation, top-1-first block reorder enabling online-softmax skip in the QSA path, and a HIP fused 256x8 router+planner / shexp-gate concat prototype, each under AK op-correctness gates.",
      "disposition": "actionable",
      "ledger_ids": [
        "L06"
      ],
      "basis": "Targets long-context decode attention and MoE routing overhead on MI210 for Qwen4 and DS41 without lossy changes."
    },
    {
      "scan_id": "S07",
      "source_ref": "intake-3449",
      "implementation_ref": "epyc-llama@32a68f0 ggml/src/ggml-cpu/ops.cpp:L11603 (one_chunk FA), L12111 (tiled FA), L12651-12672 (sparse top-k), L15918-16022 (GDN chunked + replay).",
      "mechanism": "CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1 — Test paged-kv #70's x86 long-context FA recovery (software prefetch + head-major KV layout) on Zen 5 CPU flash-attention, plus the CPU half of the Strata shexp-gate concat.",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md (cpu-decode-roofline-program)",
      "application": "Microbench prefetch distance and head-major KV layout in the tiled CPU FA path at d32k/d64k on 24T/48T/96T, plus fused shexp-gate concat in the CPU MoE gate.",
      "disposition": "actionable",
      "ledger_ids": [
        "L07"
      ],
      "basis": "Targets CPU long-context decode attention cost for Qwen4 / Qwen3.6 frontdoor on DDR5-5600 without changing numerics."
    },
    {
      "scan_id": "S08",
      "source_ref": "intake-3453, intake-3462",
      "implementation_ref": "epyc-llama@32a68f0 tests/test-backend-ops.cpp:L10596-10601; handoffs/active/autokernel-akx-program.md:L25 (cross-workload keep gate track).",
      "mechanism": "AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 — Adopt TensorLean bounds/boundary-condition and TensorRace data-race lessons as cheap AK correctness canaries (edge shapes, tail tiles, LDS race probes) without adopting the formal toolchains.",
      "consumer": "handoffs/active/autokernel-akx-program.md (autokernel-cross-workload-keep-gate)",
      "application": "Add boundary-shape (tail tiles, ne not multiple of tile, zero-length) and race-probe (repeat-run nondeterminism, LDS barrier stress) canaries to the AK keep gate for HIP and CPU kernels.",
      "disposition": "actionable",
      "ledger_ids": [
        "L08"
      ],
      "basis": "Catches silent boundary/race bugs in new P6/P7 kernels before keep decisions."
    },
    {
      "scan_id": "S09",
      "source_ref": "intake-3442, intake-3443, intake-3486, intake-3487, intake-3488, intake-3489, intake-3500, intake-3501, intake-3510",
      "implementation_ref": "epyc-orchestrator@ab2f9aa orchestration/repl_memory/strategy_store.py (SQLite FTS5 + FAISS mirrors), orchestration/repl_memory/faiss_store.py.",
      "mechanism": "MEMRL-RAW-LOG-HYBRID-FTS5-AND-MEME-EVAL-1 — Establish a hybrid FTS5 + dense + reranker raw-log retrieval baseline with explicit tombstone/dependency rows and a patched local agent-memory-benchmarks + MEME runner before any Mem-inf / EvoEmbedding investment.",
      "consumer": "handoffs/active/memory-program.md (repl-session-memory-maturity)",
      "application": "Hybrid FTS5+dense+reranker retrieval over raw logs, tombstone and dependency rows for deletion/cascade, and a patched local agent-memory-benchmarks (intake-3443/3487, Clavia patches intake-3500) + MEME (intake-3501/3510) runner on local models.",
      "disposition": "actionable",
      "ledger_ids": [
        "L09"
      ],
      "basis": "Gives memory work a measured floor and closes the deletion/cascade/absence failure class before buying heavier memory systems; Hatchery verified DolphinBench/LongMemEval/CL-Bench results only (intake-3442 anchor 5 'no' row not cited)."
    },
    {
      "scan_id": "S10",
      "source_ref": "intake-3441, intake-3271",
      "implementation_ref": "epyc-orchestrator@ab2f9aa orchestration/repl_memory/routing_graph.py:L252-320 (MiniBatchKMeans seed=42 batch=256); orchestration/routing_classifier_manifest.yaml:L12-18 (embeddinggemma2 256d).",
      "mechanism": "ROUTING-EMEANS-SPHERICAL-AB-1 — Offline A/B of standalone spherical NumpyEmeans vs Euclidean MiniBatchKMeans(seed=42, batch=256) in routing_graph.py, keeping BGE-large and embeddinggemma2 embedders unchanged.",
      "consumer": "handoffs/active/routing-program.md (routing-program)",
      "application": "Vendor the standalone NumpyEmeans spherical path and A/B it against MiniBatchKMeans on the routing graph clustering with identical embeddings; no embedder change, no IVF.",
      "disposition": "actionable",
      "ledger_ids": [
        "L10"
      ],
      "basis": "Only potential win is cosine-objective alignment with IndexFlatIP (no speed win at k<=20); IVF training pays off only above ~10^6-10^7 vectors."
    },
    {
      "scan_id": "S11",
      "source_ref": "intake-3458, intake-3491",
      "implementation_ref": "handoffs/active/context-and-token-economy.md:L319 (## Track: tool-output-compression).",
      "mechanism": "HARNESS-COST-LEDGER-AND-TOOLCAP-AB-1 — Add a per-task harness cost ledger and A/B a 2,000-token tool-output cap on our coding-agent harness.",
      "consumer": "handoffs/active/context-and-token-economy.md (tool-output-compression)",
      "application": "Per-task ledger of prompt/tool-output/reasoning tokens and a capped-vs-uncapped tool-output A/B on a fixed coding task set.",
      "disposition": "actionable",
      "ledger_ids": [
        "L11"
      ],
      "basis": "Measures and likely reduces token cost without success loss."
    },
    {
      "scan_id": "S12",
      "source_ref": "intake-3459, intake-3469",
      "implementation_ref": "handoffs/active/eval-tower-program.md:L273 (## Track: scoring-infra-standardization), L382 (EV-33 bwrap [x]).",
      "mechanism": "EV-RLVR-MULTISEED-AND-BEHAVIOR-TAXONOMY-1 — Require multi-seed pass@k reporting and a behavior taxonomy for coding-agent evals in the eval tower.",
      "consumer": "handoffs/active/eval-tower-program.md (scoring-infra-standardization)",
      "application": "Multi-seed (>=3) pass@1 with spread and pass@k reporting plus a behavior-taxonomy tag set in the scoring infra.",
      "disposition": "actionable",
      "ledger_ids": [
        "L12"
      ],
      "basis": "Prevents promoting models/checkpoints on seed noise or hidden pass@k regressions."
    },
    {
      "scan_id": "S13",
      "source_ref": "intake-3439, intake-3440, intake-3464, intake-3479, intake-3480, intake-3481, intake-3496, intake-3497, intake-3507, intake-3508, intake-3509",
      "implementation_ref": "dive-verified sources (no in-house binding yet)",
      "mechanism": "DFlash2 GGUF port, DSpine2 / SpecForge drafter training and GTO / LK-loss / VSD draft-training methods",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Dormant monitor: Open ONLY if P3 built-in MTP AL leaves material headroom below RadixArk AL 4.354 AND P5 finds a loader-compatible drafter layout.",
      "disposition": "covered",
      "ledger_ids": [
        "L13"
      ],
      "basis": "Dormant: built-in Qwen4 MTP must be measured first (P3); DFlash2 AL 4.354 is GB300 NVFP4-only and ~9% above built-in MTP ceiling 4.0; drafter training needs GPU-hours we do not schedule speculatively."
    },
    {
      "scan_id": "S14",
      "source_ref": "intake-3452, intake-3477, intake-3478, intake-3483, intake-3498",
      "implementation_ref": "dive-verified sources (no in-house binding yet)",
      "mechanism": "HiSparse GPU-as-Cache hierarchical sparse KV, XPool, UlaCache, JigSLO and GPU multitasking",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "Dormant monitor: Open ONLY when a sparse-attention model is served on MI210 with KV exceeding HBM, using HiSparse (existing SGLang HIP kernel) topology first.",
      "disposition": "covered",
      "ledger_ids": [
        "L14"
      ],
      "basis": "Dormant: XPool's 3.44x assumes G≈C; on our G<<C box (64 GiB HBM vs 1,152 GiB DDR5) HiSparse GPU-as-Cache is the right topology; no current served model exceeds HBM KV."
    },
    {
      "scan_id": "S15",
      "source_ref": "intake-3451, intake-3476, intake-3494, intake-3506",
      "implementation_ref": "dive-verified sources (no in-house binding yet)",
      "mechanism": "SAW-INT4 plain-INT4 KV cache as the MI210 low-bit KV reference",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "Dormant monitor: Open ONLY if P3 shows KV capacity, not weights, limits MI210 np/ctx for Qwen4, and only with a per-request latency guard.",
      "disposition": "covered",
      "ledger_ids": [
        "L15"
      ],
      "basis": "Dormant: SAW-INT4 (intake-3476/3494) is the plain-INT4 MI210-compatible reference but warns of a 32.7 -> 14.7 tok/s per-request drop; Dovetail FP4 KV needs FP8 MMA absent on MI210 (K1)."
    },
    {
      "scan_id": "S16",
      "source_ref": "intake-3441, intake-3431",
      "implementation_ref": "dive-verified sources (no in-house binding yet)",
      "mechanism": "e-means-trained PQ/VQ codebooks compressing the Qwen4 PLE table",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "Dormant monitor: Open ONLY if host PLE residency (21.8 GB Q8_0) becomes a binding constraint AND a BF16 KLD gate plus a new llama.cpp PQ gather op are scoped.",
      "disposition": "covered",
      "ledger_ids": [
        "L16"
      ],
      "basis": "Dormant: e-means cannot replace learned token embeddings; at most it trains offline PQ/VQ codebooks for the 10M x 2048 PLE table (~16x residency saving, not a decode speedup); PLE is host-mmapped so HBM is not the constraint."
    },
    {
      "scan_id": "S17",
      "source_ref": "intake-3445, intake-3446, intake-3490",
      "implementation_ref": "dive-verified sources (no in-house binding yet)",
      "mechanism": "Looped DeepSeek-V4.1 recurrent checkpoints and EXL3/STQ/MXFP4 loop trainer",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "application": "Dormant monitor: Open ONLY if an independent, same-harness, multi-seed replication shows a statistically significant gain over the same DS41 baseline.",
      "disposition": "covered",
      "ledger_ids": [
        "L17"
      ],
      "basis": "Dormant: 75.8% -> 84.8% is 3/33 problems (McNemar p=0.25, not significant) with a DeepInfra-vs-vLLM baseline confound and @300/@250 checkpoint cherry-picking; the eval kit is banned (K3)."
    },
    {
      "scan_id": "S18",
      "source_ref": "intake-3457, intake-3467, intake-3468",
      "implementation_ref": "dive-verified sources (no in-house binding yet)",
      "mechanism": "Mem-inf test-time evolving memory embeddings, EvoEmbedding and LMEB",
      "consumer": "handoffs/active/memory-program.md",
      "application": "Dormant monitor: Open ONLY if P9's hybrid FTS5+dense+reranker baseline leaves a stated gap on our local runner.",
      "disposition": "covered",
      "ledger_ids": [
        "L18"
      ],
      "basis": "Dormant: Mem-inf reaches 87.9% on matched LoCoMo (not 95.0%) and EvoEmbedding encodes 5.8x slower; P9 baseline first."
    },
    {
      "scan_id": "S19",
      "source_ref": "intake-3436, intake-3451",
      "implementation_ref": "dive-verified sources (no in-house binding yet)",
      "mechanism": "Declined: Dovetail FP8-MMA FP4 KV on MI210 and unreproducible Strata throughput / draft-vocab claims",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "Knowledge-only closure, no checkbox.",
      "disposition": "declined",
      "ledger_ids": [
        "L19"
      ],
      "basis": "Closed: Dovetail requires FP8 MMA that gfx90a lacks; Strata 279.6/319.6 tok/s numbers are unreproducible and the README draft-vocab pack claim was overturned by code audit (reduced EN 40.5K draft vocab would need per-slice code/non-English acceptance gates). Transferable Strata kernels are folded into P6/P7."
    },
    {
      "scan_id": "S20",
      "source_ref": "intake-3444, intake-3448, intake-3502, intake-3511, intake-3512",
      "implementation_ref": "dive-verified sources (no in-house binding yet)",
      "mechanism": "Superseded: filesystem-memory benchmark, Factory Router and TrueMemory",
      "consumer": "handoffs/active/routing-program.md",
      "application": "Knowledge-only closure, no checkbox.",
      "disposition": "context-only",
      "ledger_ids": [
        "L20"
      ],
      "basis": "Closed: Factory Router is product documentation without a reproducible routing method beyond our existing LRC1 policy; filesystem-memory and TrueMemory claims are subsumed by P9's hybrid baseline and MEME deletion/cascade evaluation."
    },
    {
      "scan_id": "S21",
      "source_ref": "intake-3447, intake-3460",
      "implementation_ref": "dive-verified sources (no in-house binding yet)",
      "mechanism": "Security quarantine: dsv41-loop-eval kit banned; SlowMist fake-Qwen report unverified",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "Knowledge-only closure, no checkbox.",
      "disposition": "declined",
      "ledger_ids": [
        "L21"
      ],
      "basis": "Closed: dsv41-loop-eval has 7 security hazards and is banned from execution; intake-3460 (SlowMist) is HTTP 403 stage1-unverified and contributes zero figures; live defense rests on dive-verified intake-3182 + P2 gguf_security_gate.py/SEC-ART-4; EV-33 bwrap is already [x] at eval-tower-program.md:L382."
    },
    {
      "scan_id": "S22",
      "source_ref": "intake-3470, intake-3442",
      "implementation_ref": "dive-verified sources (no in-house binding yet)",
      "mechanism": "Closed threads and errata: DSDE Table 4 CNNDM attribution and Hatchery hierarchy claim",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Knowledge-only closure, no checkbox.",
      "disposition": "context-only",
      "ledger_ids": [
        "L22"
      ],
      "basis": "Closed: second-reader 'no' rows recorded without auto-overturn: intake-3470 Table 4 CNNDM 234% belongs to AdaEDL, not WVIR (WVIR 234% is GSM8K); intake-3442 anchor 5 defines L0 hot cache only and does not prove hierarchy implementation/evaluation."
    }
  ],
  "outcome_reviews": {
    "L01": {
      "required_outcome": "Make Qwen4-35B-A3B ggml-org GGUFs loadable on an experimental epyc-llama branch by syncing llama.cpp #33380 -> #33626 -> #31185 plus the upstream HIP-enabled lightning-indexer, with a transformers reference-logit oracle, without touching frozen v11.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms QWEN4-35B-SYNC-ORACLE-1 in handoffs/active/model-evaluation-queue.md (qwen-mtp-llamacpp-port) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "QWEN4-35B-SYNC-ORACLE-1",
          "task_text": "- [ ] **QWEN4-35B-SYNC-ORACLE-1** [non-inference] Sync the Qwen4-35B-A3B load path onto an experimental epyc-llama branch off `production-consolidated-v11@32a68f0` in strict order `llama.cpp#33380` (3D `{k,1,hc_dim}` PLE conv + `TENSOR_ALLOW_RESHAPE`, keeping 2D Flash-Next GGUFs loadable) -> `#33626` (`case 40: 35B_A3B` at `qwen4exp.cpp:L107`, dense-FFN guard vs `L1270-1271`, `max(n_expert_used,1)` at `L159`, `tokenizer_pre==\"qwen4\"` alias at `llama-vocab.cpp:L2218`, `Qwen4-35B-A3B.jinja`) -> `#31185` (`--ple` split conversion) + upstream HIP-enabled `lightning-indexer` (drop `!GGML_USE_HIP`, `test_qsa_sparse_attn` -> `test_topk_qsa`), with a transformers reference-logit oracle (`intake-3471`, `intake-3492`, `intake-3503`, `intake-3504`).",
          "acceptance": "ggml-org Qwen4-35B-A3B Q8_0 GGUF loads on CPU and build-hip, first-N-token logits match the transformers reference within declared tolerance on fixed prompts, test_topk_qsa passes, and a pre-sync 2D Flash-Next GGUF still loads with identical logits (zero frozen v11 mutation)."
        }
      ]
    },
    "L02": {
      "required_outcome": "Close the five verified Qwen4 tokenizer/parser hazards and extend gguf_security_gate.py + SEC-ART-4 template pinning to the Qwen4 compat Jinja template before any Qwen4 GGUF is served.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1 in handoffs/active/stack-lifecycle-program.md (model-artifact-integrity) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/stack-lifecycle-program.md",
          "task_id": "SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1",
          "task_text": "- [ ] **SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1** [non-inference] Extend `scripts/utils/gguf_security_gate.py` (template analysis `L2791`, verdict `L3493`, `--require-base` `L4232-4233`) and the open `SEC-ART-4` served-template pin (`stack-lifecycle-program.md:L175`) to Qwen4-35B-A3B: add conformance fixtures proving (a) user-typed `<think>`/`<|im_start|>`/`<tool_call>` never become control IDs `248044..248319`, (b) `</parameter>`/`</function>` inside tool args are escaped, (c) schema-typed args keep string `\"75001\"` a string, (d) text between tool calls is retained, and (e) `encode()` defaults to `allow_special=False` (`intake-3472`, `intake-3493`, `intake-3505`); pin the sanitized Qwen4 template SHA.",
          "acceptance": "Six Qwen4 tokenizer/parser/template fixtures pass, gguf_security_gate.py flags the unsanitized compat template with a failing verdict, and a one-byte-modified Qwen4 template copy is refused by the SEC-ART-4 pin test."
        }
      ]
    },
    "L03": {
      "required_outcome": "Measure Qwen4-35B-A3B Q8_0 on MI210 with host-mmapped PLE (21.8 GB) and on 4x24T CPU, audit the anomalous ggml-org Q8_0 KLD (0.0359) against BF16, and measure built-in MTP acceptance before any DFlash2 investment.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 in handoffs/active/model-evaluation-queue.md (model-evaluation-queue) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1",
          "task_text": "- [ ] **QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1** [inference] Bring up Qwen4-35B-A3B on the `QWEN4-35B-SYNC-ORACLE-1` build: MI210 `Q8_0` (59.4 GB) with host-mmapped PLE (21.8 GB, not 11.5 GB) for ~37.6 GB resident + 2.02 GB MTP (~24 GiB HBM spare) at np=1/4/8 and d1k/d32k, CPU 4x24T `Q8_0` then `Q4_K_M` (PLE 14.1 GB), a BF16-reference KLD audit of the anomalous ggml-org `Q8_0` KLD `0.0359` (`intake-3434`), and built-in MTP acceptance per depth before any DFlash2 work (`intake-3432`), against same-era Qwen3.6-35B-A3B-MTP-Q8_0 baselines.",
          "acceptance": "Signed bring-up JSON records MI210 and CPU tok/s with full shape (threads/np/ctx/metric/workload), HBM residency, built-in MTP acceptance per depth, and a BF16 KLD verdict vs A/A floor for Q8_0 (and Q4_K_M), each with a stop-on-futility look."
        }
      ]
    },
    "L04": {
      "required_outcome": "Prepare (not apply) the 14-file Qwen3.6-35B-A3B-MTP-Q8_0 -> Qwen4-35B-A3B swap package for frontdoor :8070 and its aliases plus dashboards, gated on P3 evidence and P2 fixtures.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms QWEN4-35B-LINEUP-SWAP-PACKAGE-1 in handoffs/active/stack-lifecycle-program.md (model-stack-single-source-update-pipeline) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/stack-lifecycle-program.md",
          "task_id": "QWEN4-35B-LINEUP-SWAP-PACKAGE-1",
          "task_text": "- [ ] **QWEN4-35B-LINEUP-SWAP-PACKAGE-1** [non-inference] Author (do not apply) the Qwen3.6-35B-A3B-MTP-Q8_0 -> Qwen4-35B-A3B lineup swap package for frontdoor `:8070` and its aliases across the 14 orchestrator files (`stack_templates/default.yaml:L91`, `stack_topology.yaml:L80-81`, `launch_manifest.yaml:L72-76,L346`, `model_registry.yaml`, `model_descriptors.yaml`, `derived/stack_priors.yaml`, `routing_classifier_manifest.yaml:L24`, `gpu_shadow_lane_np_ceiling.yaml`, `gpu_shadow_lane_tenancy.yaml`, `autopilot_speed_ceilings.yaml`, `public_benchmarks.yaml`, `role_model_composition.py:L47`, `lrc1_routing_policy.py:L108-112`, `gpu_concurrency_admission.py:L328-405`) plus dashboards, using only `QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1` measurements and the `SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1` template SHA, with a byte-identical rollback package.",
          "acceptance": "Dry-run apply leaves zero qwen3.6-35b-a3b-mtp-q8_0 references in the 14 files, registry validators pass, ceilings cite only P3 artifacts, the template SHA matches the P2 pin, and the rollback package restores byte-identical files."
        }
      ]
    },
    "L05": {
      "required_outcome": "Offline-audit the RadixArk Qwen4 DFlash2 drafter config for a GGUF port and fold budget/curve-aware depth-control lessons (CurveK, Nightjar, AdaEDL, DSDE, BASS, Budget-Decides-Drafter, HeadStart) into the existing SpecFit controller spec.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1 in handoffs/active/speculative-decoding.md (dflash2-block-drafter-experimental-build) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1",
          "task_text": "- [ ] **INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1** [non-inference] Offline-audit `RadixArk/Qwen4-35B-A3B-Dflash2` (`intake-3435`; AL `4.354` is GB300 NVFP4 only, ~9% above built-in MTP ceiling `4.0`) against our DFlash2 loader (`common/speculative.cpp:L1360`) and SpecForge `dflash2.py` lm_head-tied width (`intake-3495`, blocking NarrowSpec `intake-2725` width folding), and extend the SpecFit controller spec (`L1381-1385`) with throughput-curve, adaptive draft-length and batch-size inputs from CurveK (`intake-3456`, `intake-3482`), Nightjar (`intake-3466`), AdaEDL (`intake-3485`), DSDE (`intake-3470`), BASS (`intake-3484`), `intake-3499`, `intake-3454`, `intake-3455`, `intake-3463`, `intake-3465`.",
          "acceptance": "Audit report states DFlash2 drafter layout compatibility and a GO/NO-GO for a GGUF port conditioned on P3 built-in MTP AL, and an offline controller simulation reports held-out renewal-rate regret vs static SpecFit for the curve/early-exit/batch-aware policy."
        }
      ]
    },
    "L06": {
      "required_outcome": "Port fa4-amd CU-aware split-KV decode + AOT cache validation and MiniMax-M4 speculative online-softmax skip (top-1 block moved to position 0) to gfx90a wave64, folding transferable Strata route_and_plan / shexp-concat ideas.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1 in handoffs/active/autokernel-akx-program.md (autokernel-all-devices-all-dimensions) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1",
          "task_text": "- [ ] **MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1** [non-inference] Port to gfx90a wave64 (`fattn.cu:L676,L1180,L1761`, `ggml-hip/CMakeLists.txt:L92`): (1) `fa4-amd` CU-aware split-KV decode + AOT cache validation (`intake-3438`); (2) MiniMax-M4 speculative online-softmax skip by moving only the top-1 QSA block to position 0 (`intake-3437`, `intake-3461`, `intake-3475`; our indexers do not emit descending-score blocks); (3) a HIP prototype of Strata `route_and_plan_256x8` fused router+planner and `ffn_gate_inp_shexp` concat (`intake-3436`); and (4) SiblingAttention prefill-decode overlap notes (`intake-3450`), each behind test-backend-ops parity and the AK keep rule.",
          "acceptance": "Each sub-lever has test-backend-ops parity on gfx90a and a same-era targeted MI210 A/B verdict under the >=2% isolated / >=5% E2E keep rule (with A/A floor); kept levers are recorded for a manual @stablequan share-out by the operator."
        }
      ]
    },
    "L07": {
      "required_outcome": "Test paged-kv #70's x86 long-context FA recovery (software prefetch + head-major KV layout) on Zen 5 CPU flash-attention, plus the CPU half of the Strata shexp-gate concat.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1 in handoffs/active/cpu-decode-roofline-program.md (cpu-decode-roofline-program) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1",
          "task_text": "- [ ] **CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1** [non-inference] Microbench `paged-kv #70` x86 long-context FA recovery (`intake-3449`: software prefetch + head-major KV layout) in the CPU flash-attention paths (`ops.cpp:L11603` one_chunk, `L12111` tiled, `L12651-12672` sparse top-k) on Zen 5 at d32k/d64k and 24T/48T/96T, plus the CPU half of the Strata `ffn_gate_inp_shexp` gate concat, keeping bit-exact outputs.",
          "acceptance": "Microbench report with bit-exact parity gives per-shape (threads/ctx) isolated FA deltas for prefetch and head-major layout, and a keep/close verdict under the >=2% isolated / >=5% E2E rule."
        }
      ]
    },
    "L08": {
      "required_outcome": "Adopt TensorLean bounds/boundary-condition and TensorRace data-race lessons as cheap AK correctness canaries (edge shapes, tail tiles, LDS race probes) without adopting the formal toolchains.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 in handoffs/active/autokernel-akx-program.md (autokernel-cross-workload-keep-gate) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1",
          "task_text": "- [ ] **AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1** [non-inference] Add TensorLean-style boundary-shape canaries (`intake-3453`: tail tiles, non-multiple-of-tile `ne`, zero-length) and TensorRace-style race probes (`intake-3462`: 100x repeat-run determinism, LDS barrier stress) to the AK cross-workload keep gate (`test-backend-ops.cpp:L10596-10601`) for HIP and CPU kernels touched by `MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1` and `CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1`, proving each canary with a seeded fault injection.",
          "acceptance": "Canary suite runs in the AK keep gate, detects seeded boundary and race faults for every touched op, and shows zero false positives on current champions within a stated runtime budget."
        }
      ]
    },
    "L09": {
      "required_outcome": "Establish a hybrid FTS5 + dense + reranker raw-log retrieval baseline with explicit tombstone/dependency rows and a patched local agent-memory-benchmarks + MEME runner before any Mem-inf / EvoEmbedding investment.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms MEMRL-RAW-LOG-HYBRID-FTS5-AND-MEME-EVAL-1 in handoffs/active/memory-program.md (repl-session-memory-maturity) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEMRL-RAW-LOG-HYBRID-FTS5-AND-MEME-EVAL-1",
          "task_text": "- [ ] **MEMRL-RAW-LOG-HYBRID-FTS5-AND-MEME-EVAL-1** [non-inference] Build a hybrid SQLite FTS5 + dense + reranker raw-log retrieval baseline on `strategy_store.py`'s existing FTS5/FAISS mirrors (Naive RAG `intake-3488` won 6/7 with dense+reranker; `intake-3489` BM25 80.45% vs dense 86.17%), add explicit tombstone and dependency rows for deletion/cascade (MEME `intake-3501`/`intake-3510`: 3% Cascade, 2% Absence), and patch a local `agent-memory-benchmarks` runner (`intake-3443`, `intake-3487`, `intake-3500`, `intake-3486`) scoring BM25/dense/hybrid/hybrid+reranker arms; Hatchery (`intake-3442`) cited only for verified DolphinBench/LongMemEval/CL-Bench results.",
          "acceptance": "Local runner reports BM25/dense/hybrid/hybrid+reranker accuracy and per-query latency on agent-memory-benchmarks plus MEME Deletion/Cascade/Absence with tombstone/dependency rows, with failures classified by reason."
        }
      ]
    },
    "L10": {
      "required_outcome": "Offline A/B of standalone spherical NumpyEmeans vs Euclidean MiniBatchKMeans(seed=42, batch=256) in routing_graph.py, keeping BGE-large and embeddinggemma2 embedders unchanged.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms ROUTING-EMEANS-SPHERICAL-AB-1 in handoffs/active/routing-program.md (routing-program) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "ROUTING-EMEANS-SPHERICAL-AB-1",
          "task_text": "- [ ] **ROUTING-EMEANS-SPHERICAL-AB-1** [non-inference] Offline A/B standalone spherical `NumpyEmeans` (`intake-3441`: faiss `contrib/e_means` ships `e_means_spherical.py` + NumPy CPU backend; overturns `intake-3271`) against Euclidean `MiniBatchKMeans(seed=42, batch=256)` in `epyc-orchestrator:orchestration/repl_memory/routing_graph.py:L252-320 @ ab2f9aa` with identical BGE-large (1024d) / embeddinggemma2 (256d, `routing_classifier_manifest.yaml:L12-18`) embeddings, scoring held-out routing replay against the IndexFlatIP cosine objective.",
          "acceptance": "Offline report over 5 seeds per arm gives held-out routing replay accuracy, cosine purity and runtime for spherical e-means vs MiniBatchKMeans with an A/A floor, and a keep/close verdict (embedders unchanged)."
        }
      ]
    },
    "L11": {
      "required_outcome": "Add a per-task harness cost ledger and A/B a 2,000-token tool-output cap on our coding-agent harness.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms HARNESS-COST-LEDGER-AND-TOOLCAP-AB-1 in handoffs/active/context-and-token-economy.md (tool-output-compression) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/context-and-token-economy.md",
          "task_id": "HARNESS-COST-LEDGER-AND-TOOLCAP-AB-1",
          "task_text": "- [ ] **HARNESS-COST-LEDGER-AND-TOOLCAP-AB-1** [non-inference] Add a per-task harness cost ledger (prompt, tool-output and reasoning tokens) and A/B a 2,000-token tool-output cap on a fixed coding task set (HarnessTax `intake-3458`: 14-26% cost cut with zero detectable success drop; Prompt-Induced Waste `intake-3491`), classifying truncation-caused failures.",
          "acceptance": "Paired capped vs uncapped runs report success with CI, token cost by category and truncation-caused failures, with an adopt/close verdict and an N/2 futility look."
        }
      ]
    },
    "L12": {
      "required_outcome": "Require multi-seed pass@k reporting and a behavior taxonomy for coding-agent evals in the eval tower.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms EV-RLVR-MULTISEED-AND-BEHAVIOR-TAXONOMY-1 in handoffs/active/eval-tower-program.md (scoring-infra-standardization) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EV-RLVR-MULTISEED-AND-BEHAVIOR-TAXONOMY-1",
          "task_text": "- [ ] **EV-RLVR-MULTISEED-AND-BEHAVIOR-TAXONOMY-1** [non-inference] Add multi-seed (>=3) pass@1 with spread, pass@k vs base, and a coding-agent behavior taxonomy to the eval tower scoring infra (small-model RLVR `intake-3459`: single-seed pass@1 hides a 52 pp spread and 22/30 pass@64 regressions below base; `intake-3469` behavioral drivers), with a regression-detection fixture.",
          "acceptance": "Eval reports carry seed spread, pass@k vs base and behavior-taxonomy tags, and a seeded pass@k regression fixture is detected."
        }
      ]
    },
    "L13": {
      "required_outcome": "Monitor DFlash2 GGUF port, DSpine2 / SpecForge drafter training and GTO / LK-loss / VSD draft-training methods",
      "review_status": "closed-with-basis",
      "review_basis": "Dormant: built-in Qwen4 MTP must be measured first (P3); DFlash2 AL 4.354 is GB300 NVFP4-only and ~9% above built-in MTP ceiling 4.0; drafter training needs GPU-hours we do not schedule speculatively. (M1 in handoffs/active/speculative-decoding.md; Trigger: Open ONLY if P3 built-in MTP AL leaves material headroom below RadixArk AL 4.354 AND P5 finds a loader-compatible drafter layout.).",
      "task_refs": []
    },
    "L14": {
      "required_outcome": "Monitor HiSparse GPU-as-Cache hierarchical sparse KV, XPool, UlaCache, JigSLO and GPU multitasking",
      "review_status": "closed-with-basis",
      "review_basis": "Dormant: XPool's 3.44x assumes G≈C; on our G<<C box (64 GiB HBM vs 1,152 GiB DDR5) HiSparse GPU-as-Cache is the right topology; no current served model exceeds HBM KV. (M2 in handoffs/active/kv-cache-program.md; Trigger: Open ONLY when a sparse-attention model is served on MI210 with KV exceeding HBM, using HiSparse (existing SGLang HIP kernel) topology first.).",
      "task_refs": []
    },
    "L15": {
      "required_outcome": "Monitor SAW-INT4 plain-INT4 KV cache as the MI210 low-bit KV reference",
      "review_status": "closed-with-basis",
      "review_basis": "Dormant: SAW-INT4 (intake-3476/3494) is the plain-INT4 MI210-compatible reference but warns of a 32.7 -> 14.7 tok/s per-request drop; Dovetail FP4 KV needs FP8 MMA absent on MI210 (K1). (M3 in handoffs/active/quantization-and-low-bit.md; Trigger: Open ONLY if P3 shows KV capacity, not weights, limits MI210 np/ctx for Qwen4, and only with a per-request latency guard.).",
      "task_refs": []
    },
    "L16": {
      "required_outcome": "Monitor e-means-trained PQ/VQ codebooks compressing the Qwen4 PLE table",
      "review_status": "closed-with-basis",
      "review_basis": "Dormant: e-means cannot replace learned token embeddings; at most it trains offline PQ/VQ codebooks for the 10M x 2048 PLE table (~16x residency saving, not a decode speedup); PLE is host-mmapped so HBM is not the constraint. (M4 in handoffs/active/quantization-and-low-bit.md; Trigger: Open ONLY if host PLE residency (21.8 GB Q8_0) becomes a binding constraint AND a BF16 KLD gate plus a new llama.cpp PQ gather op are scoped.).",
      "task_refs": []
    },
    "L17": {
      "required_outcome": "Monitor Looped DeepSeek-V4.1 recurrent checkpoints and EXL3/STQ/MXFP4 loop trainer",
      "review_status": "closed-with-basis",
      "review_basis": "Dormant: 75.8% -> 84.8% is 3/33 problems (McNemar p=0.25, not significant) with a DeepInfra-vs-vLLM baseline confound and @300/@250 checkpoint cherry-picking; the eval kit is banned (K3). (M5 in handoffs/active/deepseek-v41-flash-evaluation.md; Trigger: Open ONLY if an independent, same-harness, multi-seed replication shows a statistically significant gain over the same DS41 baseline.).",
      "task_refs": []
    },
    "L18": {
      "required_outcome": "Monitor Mem-inf test-time evolving memory embeddings, EvoEmbedding and LMEB",
      "review_status": "closed-with-basis",
      "review_basis": "Dormant: Mem-inf reaches 87.9% on matched LoCoMo (not 95.0%) and EvoEmbedding encodes 5.8x slower; P9 baseline first. (M6 in handoffs/active/memory-program.md; Trigger: Open ONLY if P9's hybrid FTS5+dense+reranker baseline leaves a stated gap on our local runner.).",
      "task_refs": []
    },
    "L19": {
      "required_outcome": "Record Declined: Dovetail FP8-MMA FP4 KV on MI210 and unreproducible Strata throughput / draft-vocab claims as knowledge-only / declined",
      "review_status": "closed-with-basis",
      "review_basis": "Closed: Dovetail requires FP8 MMA that gfx90a lacks; Strata 279.6/319.6 tok/s numbers are unreproducible and the README draft-vocab pack claim was overturned by code audit (reduced EN 40.5K draft vocab would need per-slice code/non-English acceptance gates). Transferable Strata kernels are folded into P6/P7. (K1 in handoffs/active/autokernel-akx-program.md).",
      "task_refs": []
    },
    "L20": {
      "required_outcome": "Record Superseded: filesystem-memory benchmark, Factory Router and TrueMemory as knowledge-only / declined",
      "review_status": "closed-with-basis",
      "review_basis": "Closed: Factory Router is product documentation without a reproducible routing method beyond our existing LRC1 policy; filesystem-memory and TrueMemory claims are subsumed by P9's hybrid baseline and MEME deletion/cascade evaluation. (K2 in handoffs/active/routing-program.md).",
      "task_refs": []
    },
    "L21": {
      "required_outcome": "Record Security quarantine: dsv41-loop-eval kit banned; SlowMist fake-Qwen report unverified as knowledge-only / declined",
      "review_status": "closed-with-basis",
      "review_basis": "Closed: dsv41-loop-eval has 7 security hazards and is banned from execution; intake-3460 (SlowMist) is HTTP 403 stage1-unverified and contributes zero figures; live defense rests on dive-verified intake-3182 + P2 gguf_security_gate.py/SEC-ART-4; EV-33 bwrap is already [x] at eval-tower-program.md:L382. (K3 in handoffs/active/stack-lifecycle-program.md).",
      "task_refs": []
    },
    "L22": {
      "required_outcome": "Record Closed threads and errata: DSDE Table 4 CNNDM attribution and Hatchery hierarchy claim as knowledge-only / declined",
      "review_status": "closed-with-basis",
      "review_basis": "Closed: second-reader 'no' rows recorded without auto-overturn: intake-3470 Table 4 CNNDM 234% belongs to AdaEDL, not WVIR (WVIR 234% is GSM8K); intake-3442 anchor 5 defines L0 hot cache only and does not prove hierarchy implementation/evaluation. (K4 in handoffs/active/speculative-decoding.md).",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **QWEN4-35B-SYNC-ORACLE-1** [non-inference] Sync the Qwen4-35B-A3B load path onto an experimental epyc-llama branch off `production-consolidated-v11@32a68f0` in strict order `llama.cpp#33380` (3D `{k,1,hc_dim}` PLE conv + `TENSOR_ALLOW_RESHAPE`, keeping 2D Flash-Next GGUFs loadable) -> `#33626` (`case 40: 35B_A3B` at `qwen4exp.cpp:L107`, dense-FFN guard vs `L1270-1271`, `max(n_expert_used,1)` at `L159`, `tokenizer_pre==\"qwen4\"` alias at `llama-vocab.cpp:L2218`, `Qwen4-35B-A3B.jinja`) -> `#31185` (`--ple` split conversion) + upstream HIP-enabled `lightning-indexer` (drop `!GGML_USE_HIP`, `test_qsa_sparse_attn` -> `test_topk_qsa`), with a transformers reference-logit oracle (`intake-3471`, `intake-3492`, `intake-3503`, `intake-3504`)."
    },
    {
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "task_text": "- [ ] **SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1** [non-inference] Extend `scripts/utils/gguf_security_gate.py` (template analysis `L2791`, verdict `L3493`, `--require-base` `L4232-4233`) and the open `SEC-ART-4` served-template pin (`stack-lifecycle-program.md:L175`) to Qwen4-35B-A3B: add conformance fixtures proving (a) user-typed `<think>`/`<|im_start|>`/`<tool_call>` never become control IDs `248044..248319`, (b) `</parameter>`/`</function>` inside tool args are escaped, (c) schema-typed args keep string `\"75001\"` a string, (d) text between tool calls is retained, and (e) `encode()` defaults to `allow_special=False` (`intake-3472`, `intake-3493`, `intake-3505`); pin the sanitized Qwen4 template SHA."
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1** [inference] Bring up Qwen4-35B-A3B on the `QWEN4-35B-SYNC-ORACLE-1` build: MI210 `Q8_0` (59.4 GB) with host-mmapped PLE (21.8 GB, not 11.5 GB) for ~37.6 GB resident + 2.02 GB MTP (~24 GiB HBM spare) at np=1/4/8 and d1k/d32k, CPU 4x24T `Q8_0` then `Q4_K_M` (PLE 14.1 GB), a BF16-reference KLD audit of the anomalous ggml-org `Q8_0` KLD `0.0359` (`intake-3434`), and built-in MTP acceptance per depth before any DFlash2 work (`intake-3432`), against same-era Qwen3.6-35B-A3B-MTP-Q8_0 baselines."
    },
    {
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "task_text": "- [ ] **QWEN4-35B-LINEUP-SWAP-PACKAGE-1** [non-inference] Author (do not apply) the Qwen3.6-35B-A3B-MTP-Q8_0 -> Qwen4-35B-A3B lineup swap package for frontdoor `:8070` and its aliases across the 14 orchestrator files (`stack_templates/default.yaml:L91`, `stack_topology.yaml:L80-81`, `launch_manifest.yaml:L72-76,L346`, `model_registry.yaml`, `model_descriptors.yaml`, `derived/stack_priors.yaml`, `routing_classifier_manifest.yaml:L24`, `gpu_shadow_lane_np_ceiling.yaml`, `gpu_shadow_lane_tenancy.yaml`, `autopilot_speed_ceilings.yaml`, `public_benchmarks.yaml`, `role_model_composition.py:L47`, `lrc1_routing_policy.py:L108-112`, `gpu_concurrency_admission.py:L328-405`) plus dashboards, using only `QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1` measurements and the `SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1` template SHA, with a byte-identical rollback package."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1** [non-inference] Offline-audit `RadixArk/Qwen4-35B-A3B-Dflash2` (`intake-3435`; AL `4.354` is GB300 NVFP4 only, ~9% above built-in MTP ceiling `4.0`) against our DFlash2 loader (`common/speculative.cpp:L1360`) and SpecForge `dflash2.py` lm_head-tied width (`intake-3495`, blocking NarrowSpec `intake-2725` width folding), and extend the SpecFit controller spec (`L1381-1385`) with throughput-curve, adaptive draft-length and batch-size inputs from CurveK (`intake-3456`, `intake-3482`), Nightjar (`intake-3466`), AdaEDL (`intake-3485`), DSDE (`intake-3470`), BASS (`intake-3484`), `intake-3499`, `intake-3454`, `intake-3455`, `intake-3463`, `intake-3465`."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1** [non-inference] Port to gfx90a wave64 (`fattn.cu:L676,L1180,L1761`, `ggml-hip/CMakeLists.txt:L92`): (1) `fa4-amd` CU-aware split-KV decode + AOT cache validation (`intake-3438`); (2) MiniMax-M4 speculative online-softmax skip by moving only the top-1 QSA block to position 0 (`intake-3437`, `intake-3461`, `intake-3475`; our indexers do not emit descending-score blocks); (3) a HIP prototype of Strata `route_and_plan_256x8` fused router+planner and `ffn_gate_inp_shexp` concat (`intake-3436`); and (4) SiblingAttention prefill-decode overlap notes (`intake-3450`), each behind test-backend-ops parity and the AK keep rule."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1** [non-inference] Microbench `paged-kv #70` x86 long-context FA recovery (`intake-3449`: software prefetch + head-major KV layout) in the CPU flash-attention paths (`ops.cpp:L11603` one_chunk, `L12111` tiled, `L12651-12672` sparse top-k) on Zen 5 at d32k/d64k and 24T/48T/96T, plus the CPU half of the Strata `ffn_gate_inp_shexp` gate concat, keeping bit-exact outputs."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1** [non-inference] Add TensorLean-style boundary-shape canaries (`intake-3453`: tail tiles, non-multiple-of-tile `ne`, zero-length) and TensorRace-style race probes (`intake-3462`: 100x repeat-run determinism, LDS barrier stress) to the AK cross-workload keep gate (`test-backend-ops.cpp:L10596-10601`) for HIP and CPU kernels touched by `MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1` and `CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1`, proving each canary with a seeded fault injection."
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEMRL-RAW-LOG-HYBRID-FTS5-AND-MEME-EVAL-1** [non-inference] Build a hybrid SQLite FTS5 + dense + reranker raw-log retrieval baseline on `strategy_store.py`'s existing FTS5/FAISS mirrors (Naive RAG `intake-3488` won 6/7 with dense+reranker; `intake-3489` BM25 80.45% vs dense 86.17%), add explicit tombstone and dependency rows for deletion/cascade (MEME `intake-3501`/`intake-3510`: 3% Cascade, 2% Absence), and patch a local `agent-memory-benchmarks` runner (`intake-3443`, `intake-3487`, `intake-3500`, `intake-3486`) scoring BM25/dense/hybrid/hybrid+reranker arms; Hatchery (`intake-3442`) cited only for verified DolphinBench/LongMemEval/CL-Bench results."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **ROUTING-EMEANS-SPHERICAL-AB-1** [non-inference] Offline A/B standalone spherical `NumpyEmeans` (`intake-3441`: faiss `contrib/e_means` ships `e_means_spherical.py` + NumPy CPU backend; overturns `intake-3271`) against Euclidean `MiniBatchKMeans(seed=42, batch=256)` in `epyc-orchestrator:orchestration/repl_memory/routing_graph.py:L252-320 @ ab2f9aa` with identical BGE-large (1024d) / embeddinggemma2 (256d, `routing_classifier_manifest.yaml:L12-18`) embeddings, scoring held-out routing replay against the IndexFlatIP cosine objective."
    },
    {
      "owner": "handoffs/active/context-and-token-economy.md",
      "task_text": "- [ ] **HARNESS-COST-LEDGER-AND-TOOLCAP-AB-1** [non-inference] Add a per-task harness cost ledger (prompt, tool-output and reasoning tokens) and A/B a 2,000-token tool-output cap on a fixed coding task set (HarnessTax `intake-3458`: 14-26% cost cut with zero detectable success drop; Prompt-Induced Waste `intake-3491`), classifying truncation-caused failures."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EV-RLVR-MULTISEED-AND-BEHAVIOR-TAXONOMY-1** [non-inference] Add multi-seed (>=3) pass@1 with spread, pass@k vs base, and a coding-agent behavior taxonomy to the eval tower scoring infra (small-model RLVR `intake-3459`: single-seed pass@1 hides a 52 pp spread and 22/30 pass@64 regressions below base; `intake-3469` behavioral drivers), with a regression-detection fixture."
    }
  ]
}
```
