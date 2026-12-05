# W2-B — Vosti (intake-3550) and Racer (intake-3554)

Lane head `d6f22d3`. JSON: `/mnt/raid0/llm/tmp/dive-dec05-2026/wave2_shards/wave2b.json`. Sources read from disk (PARTIAL, unread parts listed in JSON notes): `intake-3550_arxiv_2609_38981.txt`, `intake-3554_arxiv_2610_28429.txt`. Scripts: `/mnt/raid0/llm/tmp/dive-w2b/{anchors.py,build.py}`. Prior dives read first: `w1c-llmasm-qwen4-determinism.md`, `w1i-tensorlean-repo-constellation-platos.md`.

## Verdicts
| Entry | Verdict | Relevance | Credibility |
|---|---|---|---|
| intake-3550 Vosti | worth_investigating | medium | 2 (preprint, <=12 mo, known academic group, no independent replication) |
| intake-3554 Racer | adopt_patterns (taxonomy and self-config comparison, not the tool) | medium | 2 |

## intake-3550 Vosti
- **Contract.** Definition 2.1: for a fixed model and deployment configuration W (weights, dtypes, "all value-relevant aspects of the platform and implementation"), requests with equal prompt and sampler state have prefix-comparable per-request views of bitwise-identical logits and tokens. Axes tested: batch composition, chunked prefill budget, prefill-vs-decode, prefix reuse (Table 1). Not covered: thread/partition count, other hardware, dtype, compiler, multi-GPU, MoE, Gated DeltaNet (§7).
- **Technique.** Design rule: preserve each position's FP operation sequence while the runtime varies batching and cache state. Kernel configs are pinned from model and environment only (no runtime autotune, reject missing config). Two proofs: Verus engine invariant (every live or retained KV entry equals a cold recompute of its prefix) and a Triton relational verifier (tile IR + Z3) that proves selected rows bitwise-equal between batched and singleton invocations. Kernel verifier, translator, Triton compiler and Verus imports are trusted.
- **Cost.** 1.36-3.19x decode vs vLLM invariant modes on H200 NVL; 1.14-2.20x faster sessions than vLLM invariant, still slower than default modes and SGLang deterministic; prefill lower than both. Verification: engine 14,043 impl + 64,952 proof LoC, 52.9 s.
- **Test of the in-house finding.** Our CPU split-KV chunk `ceil(kv_active/nth)` (w1c, code-read, unmeasured) is outside Vosti's contract because nth is part of W. So Vosti neither confirms nor refutes it; it only says per-nth receipts are legitimate, and that cross-nth portability is a stronger, unproven-by-Vosti property. Useful parallel: Vosti found production modes fail through shape-dependent specialization (FA3 batch-wide K-length bound, SGLang wider page tables, vLLM masked-tile max replaced by 0), the same class as our nrc=1/nrc=2 chunk-parity coincidence in w1c.
- **Smallest EPYC probe (D5-W2B-01).** Vosti Table-1 style on an experimental CPU build, not the frozen v11 store: n>=20 prompts (kv<512 and >=512), full-logit hash at nth 24/48/96, two ubatch sizes, cold vs warm prefix cache, split-KV on/off. Metric: matched pairs / total (higher better). Stop on first mismatch family; all-match at kv>=512 overturns the code-reading. Region: one quarter slice, minutes.

## intake-3554 Racer
- **What it is.** PTX-level symbolic execution of kernel and reference over free inputs, exact real arithmetic, verdict Equivalent / Inequivalent+witness / Unknown. Shape reduction (2.4x mean speedup), lockstep CTA scheduler, idiom templates + exact numeric refutation + Z3.
- **Results.** 2,408 kernels, 82 bugs, 23 libraries, 76 new, 41 confirmed; 1,698 proved (70.5%), 499 refused (20.7%). Detectors on the 82-bug set: oracle differential 47, sanitizer 18, Volta 9 (audit judgment, biased to Racer's own set).
- **Limits.** Real-arithmetic model hides FP ordering and rounding; refusals on integer ops and data-dependent addresses; proofs per checked shape; references partly LLM-drafted; NVIDIA/PTX only.
- **Racer vs TensorLean.**
| Aspect | Racer | TensorLean (w1i, not re-verified) |
|---|---|---|
| Spec effort | none beyond a Python checking instance + reference | hand-written Lean tensor specs (39 spec files FA2/3/4, DeepGEMM) |
| Soundness | fails closed; trusts symbolic model, templates, Z3 | machine-checked in Lean against PTX semantics (proofs submodule absent from clone) |
| Bug classes | OOB/uninit/races, boundary, below-tolerance formulas, wrong indexing | overflow, empty input, -inf NaN, split-KV unwritten output, races |
| Libraries | FlagGems, fla, Attorch, CuPy, torchao, Liger, vLLM, 15 more | FA2/3/4, DeepGEMM, Liger |
| Reference needed | yes | tensor-level spec instead |
| HIP/AMD | no (PTX) | no (PTX) |
- **In-house gates.** `autokernel-akx-program.md:L49 @ d6f22d3` AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (open) already requires boundary canaries with seeded fault injection; `autokernel-akx-program.md:L424 @ d6f22d3` AKX-ALL-31.QDEC states equivalence checkers cannot prove bit-level dequant and uses enumeration instead, consistent with Racer's refusals.
- **Smallest adoption step (D5-W2B-02).** Add four canaries to the L49 gate: poison-filled output/scratch, red-zone guard bands, boundary-value inputs, eps-level mutation that tolerance must reject (float64 reference), plus one kernel compared against itself across launch configs. No symbolic engine needed.

## Principle x hardware
| Principle | MI210 gfx90a | EPYC Zen 5 | Cost / value |
|---|---|---|---|
| Per-position FP op sequence independent of runtime batching/config (Vosti rule) | HIP vec FA parallel_blocks is device-fixed; rule holds per GPU, Triton verifier not usable as is | Fixed chunk count independent of nth; test via D5-W2B-01 | Small / medium |
| Four-axis bitwise logit test matrix | Reusable with HIP build | Reusable as CPU receipt harness | Small / high |
| Symbolic PTX equivalence (Racer) | Not portable: needs GCN/CDNA model (wave64, MFMA, LDS) | N/A (PTX) | Large / unmeasured |
| Poison/red-zone/boundary/mutation canaries (Racer taxonomy) | Portable to test-backend-ops HIP | Portable to CPU fused ops | Small / medium |
| Self-comparison across launch configs | Portable | Portable (split count, tile) | Small / medium |

## Operator-claim check
| Claim | Status | Evidence |
|---|---|---|
| Vosti specifies batch invariance as part of its determinism contract | CONFIRMED | intake-3550 §2.3 Def. 2.1 and §2.2 Table 1 batch/chunk/prefill-decode/prefix tests; quote 'bitwise-identical logits at each output position' |
| Vosti specifies thread/partition-count invariance | NOT-FOUND-IN-SOURCE | No CPU, thread-count or partition-count contract in the read text; §7 excludes other hardware, dtypes, kernel configs, compilers; §6.1 notes that fixing SGLang's decode split-KV count does not make its attention bitwise identical |
| Vosti defines cross-hardware determinism | OVERTURNED | §7: 'It does not establish bitwise agreement across numerical dtypes, kernel configurations, compiler versions, or hardware platforms.' |
| Vosti covers CPU/llama.cpp | OVERTURNED | §2.2: all experiments on one NVIDIA H200 (BF16); engine is Rust+Verus with Triton kernels; single-GPU only (§7) |
| Our CPU FA split-KV chunk=ceil(kv_active/nth) makes bytes thread-count dependent | PARTIAL | From w1c dive code reading (ops.cpp:14105 @ llama.cpp 32a68f0), not measured; not testable from Vosti. Under Vosti's definition nth belongs to the fixed configuration W, so receipts are valid per-nth |
| Racer is comparable to TensorLean in spec effort | PARTIAL | Racer needs no hand-written spec but needs a reference kernel plus a Python checking instance; TensorLean needs hand-written Lean tensor specs (w1i) |
| Racer works on HIP/AMD | OVERTURNED | PTX-level, NVIDIA RTX PRO 6000 / CUDA 13.1 setup (§7); no AMD mention in the read text |
| Racer is sound/complete | PARTIAL | Fails closed (Unknown/refused), but 20.7% of kernels refused, proofs hold per checked shape/config, trusts symbolic model, idiom templates and Z3 encoding |

## Per-claim verdicts
| Entry | # | Claim | Status |
|---|---|---|---|
| 3550 | 0 | Deterministic = bitwise-identical logits at each output position for f | CONFIRMED |
| 3550 | 1 | Production deterministic modes (vLLM batch-invariant, SGLang determini | CONFIRMED |
| 3550 | 2 | Vosti passes 5,488 bitwise-matched pairs (784 per model x 7 Llama/Gemm | CONFIRMED |
| 3550 | 3 | Design rule: pin kernels and launch configs from model+environment onl | CONFIRMED |
| 3550 | 4 | 1.36-3.19x decode throughput vs vLLM invariant modes on H200 NVL (batc | PARTIAL |
| 3550 | 5 | Scope limit: single-GPU only | CONFIRMED |
| 3550 | 6 | Guarantee does not cover other dtypes, kernel configs, compiler versio | CONFIRMED |
| 3550 | 7 | Evaluation hardware is one NVIDIA H200 with BF16 Llama3.1-8B/Gemma3-4B | CONFIRMED |
| 3550 | 8 | Verification effort: engine 14,043 impl LoC + 64,952 proof LoC, Verus  | CONFIRMED |
| 3554 | 0 | 82 real bugs in 23 libraries, 76 previously unknown, 41 confirmed, ove | CONFIRMED |
| 3554 | 1 | Racer works at PTX level (NVIDIA virtual ISA) | CONFIRMED |
| 3554 | 2 | Needs a second program as reference implementation | CONFIRMED |
| 3554 | 3 | Expressions are exact (real-arithmetic): reduction reordering changes  | CONFIRMED |
| 3554 | 4 | Of 82 bugs an oracle differential tester could detect only 47; sanitiz | PARTIAL |
| 3554 | 5 | Coverage: 1,698 of 2,408 kernels proved Equivalent (70.5%) but 499 (20 | CONFIRMED |
| 3554 | 6 | Shape reduction lowers mean end-to-end time 14.5 s to 6.0 s (2.4x) on  | CONFIRMED |
| 3554 | 7 | References for many comparisons were drafted by an LLM agent | CONFIRMED |
| 3554 | 8 | Six bugs lie below tolerance and are invisible to differential testing | CONFIRMED |
| 3554 | 9 | Evaluation GPU is NVIDIA RTX PRO 6000; no AMD/HIP evaluation | CONFIRMED |

## Derived actionables
| id | action | disposition | owner |
|---|---|---|---|
| D5-W2B-01 | CPU determinism receipt probe in Vosti Table-1 style on an experimental CPU build (never the frozen v11 store): same prompts (n>=20, kv>=512 and <512), greedy f... | immediate | handoffs/active/cpu-decode-roofline-program.md#track-cpu-decode-roofline-program |
| D5-W2B-02 | Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 with Racer's four blind-spot canaries for fused-vs-unfused HIP/CPU kernels: (1) poison-fill (NaN / 0xFF pattern... | immediate | handoffs/active/autokernel-akx-program.md#track-autokernel-cross-workload-keep-gate |
| D5-W2B-03 | Monitor for an AMDGCN-capable symbolic or bitwise equivalence checker (ingest arXiv 2609.11356 and 2609.19611 first); do not build a PTX-to-GCN port of Racer.... | monitor | handoffs/active/autokernel-akx-program.md#track-autokernel-cross-workload-keep-gate |

## Dive-surfaced sources
| Source | bears_on | recommend | reason |
|---|---|---|---|
| arxiv:2609.11356 | intake-3550 | ingest-and-dive | Directly relevant to MI210 gfx90a bitwise equivalence of fused kernels; not in intake_index. |
| arxiv:2605.30218 | intake-3550 | ingest-and-dive | Cited verbatim in Vosti refs; not in intake_index. |
| https://github.com/QDelta/Vosti | intake-3550 | ingest-and-dive | URL given verbatim in the paper conclusion; harness is reusable as CPU receipt template. |
| arxiv:2609.19611 | intake-3554 | ingest-and-dive | Seen in search result; not in intake_index; possibly the better fit for fused-kernel gates. |
| arxiv:2609.11356 | intake-3554 | ingest-and-dive | Search snippet says it reads PTX and AMDGCN. |

Adversarial pass: 1 search for Vosti, 2 for Racer; no independent replication or criticism found (provisional). Already in intake_index and so not re-surfaced: LLM-42 (2601.17768), Volta (2511.12638).

Artifact audit: clean
