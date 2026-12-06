# w2d-kv2-code-gatesight-js2-code: KVsquared repo (intake-3612), GateSight (intake-3614), JS2 repo (intake-3613)

Dive date 2026-12-06. Lane head 5d731fe. Extends d13-kv2-js2 (paper-level claims for KV2 and JS2 are not repeated). JSON: out/kv2repo.json, out/gatesight.json, out/js2repo.json.

---
## Entry 1: KVsquared repo (key `kv2repo`) @ 1d7d5bd724ec7b3babebcbbe4019001e8fdd5935

Read in full: kvsquared_press.py (168 lines), kvzip_press.py (403), attention_patch.py, keydiff_press.py, base_press.py (model list), registry, tests, pyproject, LICENSE head, README. Other kvpress presses are upstream code and were not read. Nothing was executed.

### Claim table
| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | `KVSquaredPress(KVzipPress)` in a kvpress 0.5.3 fork; KeyDiff default proxy; nested self-refinement; registry has only `kvsquared` and `kvsquared_iterative` | CONFIRMED | kvsquared_press.py:L21, README; evaluate_registry.py:L94-L95 |
| 1 | Code matches the paper: 4096 chunks, top_ratio = 1 - compression_ratio, KeyDiff averaged over heads and layers, probes = selected token ids appended after the cache (no repeat prompt), score = amax over group and probe queries, 4 sinks pinned at 1.0, global bottom-k then per-layer head-wise indices | CONFIRMED | kvsquared_press.py:L46,L59,L116; kvzip_press.py:L242,L360,L382 |
| 2 | Eviction is masking only: fake-key overwrite at decode, cache tensors never shrink | CONFIRMED, narrows paper | attention_patch.py:L47,L79 |
| 3 | Dense-layer assumption: `layer.self_attn` loops, `num_hidden_layers` score tensor, global top-k, probe pass through full model | PARTIAL (hybrid failure modes inferred, not run) | kvsquared_press.py:L121; kvzip_press.py:L229 |
| 4 | Apache-2.0; torch>=2.3.1, transformers 4.56 to <5.3; eager unsupported; batch size 1; tokenizer from `model.config.name_or_path`; masks on module attributes | CONFIRMED | pyproject, kvzip_press.py:L97,L391 |

### Settled questions
- **What is implemented**: one press class plus changes in kvzip_press.py. The proxy is whatever `inner_press.score()` returns; only KeyDiff is registered. Other proxies from the paper's ablation (Knorm, CUR, StreamingLLM, random) are reachable only by constructing `inner_press` by hand.
- **Algorithm vs paper**: matches (chunk 4096; rho = retained fraction via `_effective_top_ratio`; probe pass; max-attention; head-wise mask). The score tensor is `[layers, 1, kv_heads, context]`; non-layerwise mode takes the lowest `numel * compression_ratio` scores across all layers and heads; per-layer selection is then flattened over heads (head-wise mask).
- **Real or masking**: masking only. `masked_key_indices` is set per attention module; the patched attention overwrites those key rows with a fake key during decode/question forwards (it resets to None whenever query length equals key length, i.e. at prefill). The docstring says it does not reduce peak memory. Masks are stored on modules, not in the cache.
- **Model support**: `SUPPORTED_MODELS` = Llama, Mistral, Phi3, Qwen2, Qwen3, Gemma3 (warning only). On a 10-of-40 hybrid (inference, not run): (a) `layer.self_attn` access fails on GDN layers; (b) if patched, rows of `score_val` for GDN layers stay at zero and the global bottom-k would spend the pruning budget on them first, so the attention layers would be pruned less than nominal; (c) the probe forward runs the whole model on a non-contiguous token subset against the shared cache, advancing recurrent state, and only attention KV is trimmed back. A hybrid port needs state fork/restore around the probe pass (the lane's prefix-fork work covers the mechanism) and attention-layer indexing.
- **Dependencies/licence**: Apache-2.0; HF transformers pipeline; flash-attn optional; no vLLM or llama.cpp path. README states EACL 2027 Findings.
- **Offline on a saved prefix**: only inside the press context manager around one HF forward with `input_ids` and `past_key_values` passed as keywords; compression runs at context exit. A saved-and-reloaded cache loses the masks. A realistic offline replay is `with press(model): model(input_ids=ids, past_key_values=DynamicCache())`, then continue with the question on the same modules.

### Principles, MI210 and Zen 5
| Principle | MI210 | Zen 5 |
|---|---|---|
| Cheap key-geometry proxy then probe pass costing about rho x prefill | works (torch-ROCm HF path untested; no custom kernel) | works; ~2% of a prefill at 2% budget (estimate, unmeasured) |
| Masking instead of compaction | works but frees no HBM | works, frees no RAM |
| Physical ragged-per-head eviction | blocked in this repo; needs ragged-KV kernels, high port cost | same |
| Hybrid GDN layers | blocked until state fork/restore and attention-layer indexing are added | same |

### Ledger
1. Dense-model replay vs EA on one saved prefix (monitor; host run).
2. Masking-only caveat on bytes-saved arithmetic (knowledge-only).

### Surfaced sources
- https://github.com/NVIDIA/kvpress (decline; the fork carries everything).

Adversarial: three searches, no reproduction or hybrid port found (provisional). Credibility null (repo).

---
## Entry 2: GateSight (key `gatesight`), arXiv 2610.14754v2

Read in full: v2 HTML (abstract, Secs 1-7, Tables 1-17 incl. per-budget tables, captions, Appendices A-J) and the released-code README (hideinsewer/GateSight @ 328b5e31ebed, MIT; plugin code not read).

### Claim table
| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | MLP on preceding-GDN (beta, g, ||v||) scores attention KV; gate-proportional layer budgets | CONFIRMED | Sec 4.1-4.2, Eq 3-4 |
| 1 | Only Qwen3.8-27B (16 attn/64) and Qwen3.8-Flash-Next (12 QSA/48) tested; per-model estimator | CONFIRMED, narrows | Sec 2, App J |
| 2 | Headline numbers vs KVzap/KVzip/TriAttention/KeyDiff | CONFIRMED | Sec 5.2, Tables 3, 8-10 |
| 3 | Failure cases: verbatim recall, high budgets, KeyDiff on Flash-Next RULER, tiny prompts | CONFIRMED | Sec 5.2, Fig 11 and Table 10 rows |
| 4 | Cost: no recompute; 0.254 s per 256K; hooks add 7.9%; throughput from freed pages | PARTIAL | Sec 5.3, App H, Table 17 |
| 5 | Code released and what it needs | CONFIRMED | footnote, README |

### Method (how recurrent state scores attention KV)
Per attention layer l and KV head h, an independent 864->64->1 GELU-sigmoid MLP (432 inputs at the first attention layer) reads, per token, beta, g and ||v|| of the 48 GDN value heads across the up to 6 preceding GDN layers. No positional features. Labels are leave-one-out continuation utility (Eq 2: max over 4 sampled 128-token self-continuations of the ungated output perturbation from deleting the entry), computed once offline on 2,428 Nemotron 1K-token documents. Training cost: 3.4M parameters (27B), 1.3M (Flash-Next), AdamW 12 epochs, one RTX PRO 6000 96 GB for labelling. At serving the scores come out of prefill as a by-product (a vector norm per token), top-K per layer is kept, GDN states are left untouched. Layer budgets K_l are proportional to offline output-gate means w_l (range 0.022-0.459 on 27B, 21.2x), floor 4. Within-layer selection is head-specific but counts are head-uniform per layer so vLLM per-layer block tables work (ragged per-head paging costs +10.6 to +29.5% TPOT at 260K).

### Evaluated models, budgets, exact numbers (H200, vLLM 0.28, authors' runs)
| Suite (27B unless noted) | Budget | GateSight | KVzap | KVzip (2-pass) | Other |
|---|---|---|---|---|---|
| SCBench semantic (7 tasks) | p=0.1 | 44.6 (FullKV 46.4) | 33.9 | 29.5 | Flash-Next: 47.8 vs 48.4 FullKV; KVzap 23.1, KVzip 24.5 |
| SCBench 12-task mean (nine budgets) | all | 53.9 | 55.2 | 56.2 | Flash-Next: 49.5 / 47.8 / 53.7 |
| SQuAD v1.1 mean | all | 88.9 | 82.2 | 81.2 | p=0.1: 54.4 vs 18.5 / 18.0; Flash-Next 73.4 vs 52.8 / 51.6 |
| GSM8K mean | all | 82.3 | 72.1 | 72.0 | p=0.1: 43.0 vs 6.0 / 5.0; Flash-Next 56.6 vs 38.3 / 41.8 |
| RULER-4096 mean | all | 92.3 | 88.6 | 83.4 | KeyDiff 81.2; Flash-Next: GateSight 79.4, KeyDiff 79.9, KVzap 62.4, KVzip 74.0 |
| AIME24/25 (60 problems) caps 4096/3072/2048 | mean | 90.6 | 86.1 | n/a | TriAttention 81.7, KeyDiff 62.8, FullKV 95.0 |

Gate allocation alone adds +2.9 to +6.9 points over flat budgets with GateSight scores fixed (Table 2). Expected Attention and KV2 are not baselines.

### Cost
Scoring 256K tokens: 0.254 s (27B; 0.55% of 46.3 s prefill), 0.200 s (Flash-Next; 1.4% of 13.9 s) vs KVzip 99.2 s / 52.8 s and KVzap 1.073 / 0.247 s; KeyDiff is faster still (0.084 / 0.030 s). Unfused Python hooks that capture the GDN scalars add 3.67 s (7.9%) to a 27B 256K prefill. Throughput at 260K on one H200: 27B batch capacity 4->41 and 34.2->350.4 tok/s eager (418.5 with graphs) at p=0.1; single-request TPOT 112.3->67.2 ms eager. Flash-Next 74.1->388.2 tok/s.

### Recurrent-state recompute
None. Scores need no extra forward pass; evicting an attention entry leaves GDN states intact; compacted children are forked from a parent session and recurrent states restored (Appendix A). The model afterwards sees a full-prefix GDN summary and a sparse attention set; the paper's quality numbers are the measure of that mismatch.

### Failure cases
Verbatim lookup and mid budgets (KVzip/KVzap lead, SCBench 12-task mean on 27B 56.2/55.2 vs 53.9); high budgets p>=0.6 (e.g. SCBench 27B p=0.5: 57.4 vs KVzip 62.6); KeyDiff beats it on Flash-Next RULER at p<=0.4 (57.3 vs 47.5 at p=0.1); prompts of ~100 tokens at p<=0.2 leave 2-5 QSA blocks and GSM8K collapses; useless for pure-attention models. Single-seed 60-100 item suites.

### Applying it to the lane
- The lane's hybrid 27B is Qwen3.8-27B, the model for which trained estimators ship (configs/qwen38_27b/mlp_scorers_umax.npz, gate_heads.json). Flash-Next in App J is a `Qwen4ExpForConditionalGeneration` with 12 QSA layers, the closest evaluated relative of Qwen4-35B-A3B (10 of 40); that model needs its own labelling and training (35B bf16 does not fit one 64 GB MI210).
- Lane context: the deployed selector is Expected Attention via `llama_kv_compress` and it scored 1/32 on the hybrid 27B at keep 0.8 (long-context-program.md:L207-L212 and L217-L218 @ 5d731fe); EA-POOL-SCREEN is open to separate scorer from mechanics; S8 sweeps keep_ratio/layer_weights (L231-L236); monitor M6 (kv-cache-program.md:L993) says runtime eviction is dormant on hybrids because of the PFXC-A4 constraint.
- **Smallest offline replay (GS-27B-SCORE)**: Stage A (CPU, no eviction): capture beta/g/||v|| for the 48 GDN layers on 3 saved prefixes with HF hooks, apply the shipped npz MLPs in numpy, compare top-10% overlap and Spearman with EA scores. Stage B (needs a host read of `src/llama-kv-compress.cpp:L326-L334` and a run): inject GateSight keep lists, 60 AM-PORT-2B items at keep 0.8 then 0.5; KEEP iff within 3 items of FULL (the EA-POOL-SCREEN rule). Whether `llama_kv_compress` accepts per-head external keep lists is NOT answerable from here.

### Principles, MI210 and Zen 5
| Principle | MI210 | Zen 5 |
|---|---|---|
| Scoring from signals GDN already computes (O(n), no attention matrix) | works with change: MLP trivial; need beta/g/||v|| out of the HIP gated-delta-net path (host read) | works; 3.4M-param MLP, estimated ~1 TFLOP-class for 262K tokens, seconds on 96 cores (unmeasured) |
| Gate-proportional per-layer budgets, head-uniform counts | works; metadata only | works |
| Physical page release (vLLM plugin) | blocked: CUDA-13/torch 2.13/vLLM 0.28 plugin; the lane's server is llama.cpp, port cost = keep-set interface into `llama_kv_compress` | same |
| Capacity gain at long ctx (B_max 4->41) | applies by bytes: attention KV in HBM at np x ctx shrinks with p; MI210 gain scales with the 10 attention layers only | n/a (DDR5-bound decode: shorter attention reads help) |

### Ledger
1. GS-27B-SCORE replay (task; long-context-program.md#track-attention-matching-kv-compaction).
2. Fused extraction and MLP timing on Zen 5 and MI210 (task, after Stage A shows disagreement with EA).
3. Qwen4-35B-A3B estimator training (monitor until the 27B result).

### Surfaced sources
- https://github.com/hideinsewer/GateSight (ingest-and-dive; read README only).
- https://arxiv.org/pdf/2611.07605 (ingest-and-dive; title only).
- https://arxiv.org/pdf/2609.27470 (decline).

Adversarial: three searches; the repo exists and ships estimators; no independent replication; a search snippet quoting a weaker claim ('three of four model-benchmark pairs, five methods') suggests a v1 abstract (restatement, not corroboration).

Credibility 1 (<=12 months +1; no peer review; university group; no commercial bias; no independent corroboration).

---
## Entry 3: JS2 repo (key `js2repo`), Wenz0101/JS2 @ 9b91689d2a10fce5b59a38c3c894933aa51b7899

Partial read (322 MB repo is two upstream engine forks plus the router). Read: README, router.py SD/priority sections, predictor.py, config, `__main__`, vLLM change summary, dispatcher, BatchDescriptor, toggle script, SGLang launch scripts and NONSD graph section. Not read: rest of the vLLM/SGLang trees, worker diffs (taken from the repo's own summary), vllm_request_processor.py, backend metrics modules, tests, traces (Git-LFS stubs).

### Claim table
| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | Repo is BASS-Code; EAGLE3 is the only drafter; licences | CONFIRMED | README, launch_sglang_asd.sh:L9, scheduler/LICENSE.md |
| 1 | No B* profiler; manual threshold default 64; hysteresis 0.75 | CONFIRMED, overturns d13 assumption | __main__.py, router.py:L141,L1221 |
| 2 | Load = running + about-to-resume, 5 s cadence, vLLM only | CONFIRMED | router.py:L91,L1303; `__main__` |
| 3 | Estimator: typed table lookup; SRTF only with a non-default flag | PARTIAL | predictor.py:L27,L600,L624; router.py:L992 |
| 4 | Per-mode CUDA graphs captured at init; keys | CONFIRMED | dispatcher:L155; vllm summary; eagle_worker_v2.py:L114,L130 |

### Settled
- **Drafters**: EAGLE3 (local dirs `Qwen3-14B-eagle3-new`, `Qwen3-32B-eagle3-sglang`; vLLM example 3 speculative tokens). SGLang switching: EAGLE/EAGLE3, topk=1 only. The paper names no drafter; no MTP, n-gram or DFlash.
- **B\***: no profiling script. `--sd-switch-threshold` (default 64, the paper's A100-70B-TP4 figure; others in the paper: 36, 28, 52, 40). Rule: SD off at projected batch >= T, back on at <= int(0.75 T) (64/48). `scripts/toggle_speed-test.sh` runs one batch size (default 64) x 5 runs per mode, writes `metrics.tsv` (per-request JCT), `summary.tsv`, `aggregate_summary.tsv` (avg, p50, p90, p95 JCT, throughput); B* has to be found by looping it manually.
- **Estimator inputs**: workflow type (A/B/C), `num_plan_steps` (A: plan - step), `prefix_k`, `state_bucket` (+ previous state for C) from keyword matching on the last action/observation, trained from trainset traces (hard-coded `/home/wenv/...` default). B uses conditional mode, C median, fallback to step-only counts; needs >= 3 samples. SRTF key `(predicted, step_count, program_id)`; policy default is `original`, so the estimator is off unless `--scheduler-policy predicted_remaining_steps`.
- **Cadence**: SD decisions come from `num_requests_running` polled every 5 s plus programs about to resume; "iteration-level" is the application of a toggle, not the decision rate.
- **Per-mode CUDA graphs**: vLLM: `BatchDescriptor` gains `uniform_decode_query_len` and `aux_hidden_state_outputs`; spec-configured engines register an extra qlen=1 FULL decode graph set (sizes 1,2,4, step 8 to max, step 16 above 256) with its own padding table; the flag `spec_decode_enabled` is snapshotted in `SchedulerOutput`. SGLang: separate target-only graph runners and attention backends, pow2 buckets up to 128, coexisting with SD graphs; FlashInfer workspace shared (512 MiB per backend saved). Everything is captured at start; keyed by padded batch size and mode, not by active-slot-count changes.
- **Licence**: scheduler MIT (Hao Kang), vLLM/SGLang Apache-2.0, no root licence file.

### Principles, MI210 and Zen 5
| Principle | MI210 | Zen 5 |
|---|---|---|
| Hard SD on/off from batch with hysteresis | works; B* must be re-measured per np | works; branch in decode loop |
| Pre-captured per-mode graphs, padded buckets | works with change: hipGraph per (slot bucket x mode); lane's reuse break is slot-count keyed | not applicable |
| Typed remaining-step SRTF | works but no queueing regime in lane | same |

### Ledger
1. B* curve at np 1,2,4,6,8 spec on/off (task; speculative-decoding.md#track-specfit; compare with L100-L101 and L383-L386).
2. HIP graph key (slot bucket x mode x qlen) design (task; host read).
3. SRTF/5 s metrics loop (decline).

### Surfaced sources
- https://arxiv.org/pdf/2608.24004 (decline; search summary says SD slower above batch 32).

Credibility null (repo). Adversarial: three searches, no replication, the release may lag the paper.

Artifact audit: clean
