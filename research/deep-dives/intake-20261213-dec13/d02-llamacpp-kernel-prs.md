# d02 — Upstream llama.cpp kernel PRs against v13.1

lane_head: b804b1e970e5852ecff83e37da81f34e9f800062  
Assigned: intake-3981 (#34534), intake-3982 (#34472), intake-3983 (#34498), intake-3984 (#34480).  
Comparison: `v13.1@b50185a54` in `/mnt/raid0/llm/llama.cpp-experimental`, read through `git show`/`ls-tree` only. Audit date: 2026-12-13.

Packed classic dequantization, long-context phase fidelity and bounded indexer rebuilds offer distinct opportunities. The reported MSVC broadcast gain does not transfer directly to current Linux production. S1 already fixed several major QSA allocations; that does not bound every sequence-edit rebuild.

## Source custody

All four saved PR descriptions, complete extracted diffs and all saved issue comments were read. Every PR was open/unmerged at capture; this is a frozen-source audit, not a later upstream status claim. Issue-comments capture does not establish review-thread completeness. Extracted diffs are flattened: `:1` denotes the entire flattened diff; raw multiline files retain original sections. All four raw diff SHA-256 values were checked against fetch_manifest.json. Claim quotes below are exact substrings of the extracted text.

| Intake / PR | Head revision | Base revision | Exact manifest primary and diff URLs |
|---|---|---|---|
| intake-3981 / #34534 | `aeee6a5b4d7835ae2d6680a056f0a952851693a0` | `b344b48b1fd6c54eaaf976d1743f7f0459e5d196` | [https://api.github.com/repos/ggml-org/llama.cpp/pulls/34534](https://api.github.com/repos/ggml-org/llama.cpp/pulls/34534) / [diff](https://patch-diff.githubusercontent.com/raw/ggml-org/llama.cpp/pull/34534.diff) |
| intake-3982 / #34472 | `33847ea484e599d104ff9ae163e1e7845ee78654` | `a4b2f3b199bf8aef260b04c13ddddad32225a0ea` | [https://api.github.com/repos/ggml-org/llama.cpp/pulls/34472](https://api.github.com/repos/ggml-org/llama.cpp/pulls/34472) / [diff](https://patch-diff.githubusercontent.com/raw/ggml-org/llama.cpp/pull/34472.diff) |
| intake-3983 / #34498 | `59e3587a99c453a2e29bca2c4a212f226ffdd9e6` | `a96a04da020c5ca9bc881d9752d67d409436295a` | [https://api.github.com/repos/ggml-org/llama.cpp/pulls/34498](https://api.github.com/repos/ggml-org/llama.cpp/pulls/34498) / [diff](https://patch-diff.githubusercontent.com/raw/ggml-org/llama.cpp/pull/34498.diff) |
| intake-3984 / #34480 | `58fa2c7ed7777792c095c42e639c03148c5d2e15` | `e3473aa5c01f53482aaa1bb5174e26673faf2ccf` | [https://api.github.com/repos/ggml-org/llama.cpp/pulls/34480](https://api.github.com/repos/ggml-org/llama.cpp/pulls/34480) / [diff](https://patch-diff.githubusercontent.com/raw/ggml-org/llama.cpp/pull/34480.diff) |

## Claim-by-claim audit

CONFIRMED means source/code support, not independent performance reproduction. PARTIAL limits scope or evidence. The subsequent local audit distinguishes unsupported transfers from source claims.

| Claim | Audit | Assertion | Exact saved-source evidence |
|---|---|---|---|
| intake-3981 C0 | CONFIRMED | Classic HIP dequantization reuses packed table16 lookup. | `06_llamacpp_34534.diff.txt:1`: `static __device__ __forceinline__ void dequantize_q4_table(const uint8_t * q4, const int8_t * table` |
| intake-3981 C1 | CONFIRMED | BF16 scalar fallback protects register pressure. | `06_llamacpp_34534.diff.txt:1`: `// Packed lookups can increase VGPR pressure in BF16 GET_ROWS on HIP.` |
| intake-3981 C2 | PARTIAL | Resource reductions are reported on gfx906, not MI210. | `06_llamacpp_34534_pr.json.txt:39`: `\| Convert \| IQ4_NL \| 96 → 75 \| 10 → 2 \| 16 → 13 \| 10 → 10 \|` |
| intake-3982 C0 | CONFIRMED | Explicit broadcasts change the tiled VNNI microkernel. | `07_llamacpp_34472.diff.txt:1`: `return _mm512_broadcastd_epi32(_mm_loadu_si32(p));` |
| intake-3982 C1 | CONFIRMED | Activation addressing is hoisted under a layout assertion. | `07_llamacpp_34472.diff.txt:1`: `static_assert(TILED_MICRO % NG == 0, "subblock groups must not wrap the 16-row interleave");` |
| intake-3982 C2 | PARTIAL | The reported improvement uses Windows MSVC on a Zen 5 client. | `07_llamacpp_34472_pr.json.txt:39`: `Tested on AMD Ryzen AI 9 365 (Zen 5), Windows 11, MSVC 14.44, AVX512_VNNI build` |
| intake-3983 C0 | CONFIRMED | CPU double and GPU double-float improve phase precision. | `08_llamacpp_34498.diff.txt:1`: `// 3-term Cody-Waite 2*pi reduction (72-bit 2*pi) into [-pi, pi].` |
| intake-3983 C1 | CONFIRMED | Regression coverage adds 1M positions across modes, frequencies and YaRN. | `08_llamacpp_34498.diff.txt:1`: `const int32_t positions[] = {65536, 262144, 1048576};` |
| intake-3983 C2 | PARTIAL | Avoiding device FP64 is motivated by consumer GPU throughput. | `08_llamacpp_34498_pr.json.txt:39`: `on an RTX 5060 Ti (`sm_120`, 1/64 FP64 throughput)` |
| intake-3983 C3 | CONFIRMED | Reported verification excludes end-to-end GGUF perplexity. | `08_llamacpp_34498_pr.json.txt:39`: `no end-to-end GGUF model perplexity run was performed on this machine.` |
| intake-3984 C0 | CONFIRMED | A vec retry avoids full-cache conversion after compute-buffer reservation failure. | `09_llamacpp_34480.diff.txt:1`: `compute buffer allocation failed, retrying with the vec flash-attn kernel for kv_rows` |
| intake-3984 C1 | CONFIRMED | Re-pooling uses bounded chunks defaulting to 32768 pools. | `09_llamacpp_34480.diff.txt:1`: `const int64_t n = v ? atoll(v) : 32768; + return n > 0 ? (uint32_t) n : 0;` |
| intake-3984 C2 | PARTIAL | The author reports Qwen4 load recovery across consumer GPU configurations. | `09_llamacpp_34480_pr.json.txt:39`: `Master fails to allocate the compute buffer on the 4060, 5060 + 3060, CMP pair and 4070; the branch loads all of them.` |
| intake-3984 C3 | CONFIRMED | GLM pooling changes lack real-weight validation. | `09_llamacpp_34480_pr.json.txt:39`: `GLM-5.3-Flash (glm5-next) shares the re-pool change but was not tested with real weights.` |

| Derived claim | Audit | Local/source evidence |
|---|---|---|
| v13.1 already has packed classic conversion for all three formats | OVERTURNED | `b50185a54:ggml/src/ggml-cuda/convert.cu:459`, `:477`, `:494` use scalar lookup. Packed helper exists in `vecdotq.cuh:34` with consumers `:317` and `:1883`, a different route. |
| #34472 changes our x86 IQ2/IQ1 8x16 VNNI kernel | OVERTURNED | Full diff touches only `tiled/tiled-kernel.cpp`, absent from champion tree. `arch/x86/quants.c:4179`, `:4297`, `:5232` have corresponding vec-dot functions with AVX2 branches. This does not inventory every out-of-line IQK matrix consumer. |
| Linux needs the new intrinsic to avoid GPR broadcast | OVERTURNED for isolated helper | GCC15.2 emits identical memory-source vpbroadcastd; AMD Clang18 emits identical memory-source vbroadcastss for both forms. Full-loop hoisting/scheduling remains unmeasured. |
| #34498 proves 2M quality or native-FP64 inferiority on MI210 | NOT-FOUND-IN-SOURCE | Maximum explicit oracle position is 1,048,576, not 2,097,152. Author excludes model perplexity; measured GPU is RTX5060Ti. |
| S1's fix makes all of #34480 redundant | OVERTURNED | Query chunking/mask elision/V=0 exist, but `qwen4exp.cpp:1057` still gathers all n_rc rebuilt blocks before query chunking. |
| #34480 adds selected-row-sized MMA conversion scratch | OVERTURNED | It changes vec eligibility and reserve retry, avoiding conversion via indexed reads; no new MMA scratch layout is implemented. |

## Performance principles and direct hardware comparison

### intake-3981 — #34534 packed table lookup

Champion `convert.cu:459–508` has scalar IQ4_NL/IQ4_XS/MXFP4 loops. MMQ/MMVQ already use packed helper via `vecdotq.cuh`; do not count these as new beneficiaries. `getrows.cu:397` selects the scalar float2 IQ4_NL helper (`dequantize.cuh:38–43`); dispatch ends at `getrows.cu:433` without IQ4_XS/MXFP4 cases. Upstream uses a newer eight-output templated helper. Merely moving the packed helper does not accelerate our standalone convert bodies: adapt those bodies and the IQ4_NL gather interface. New GET_ROWS types are build costs to estimate, not decline reasons (D02-A1).

On MI210 gfx90a CDNA2 wave64, byte permutations exchange divergent table loads for ALU work and four packed table words. The gfx906 table's 10→2 or 11→3 global-load instructions are neither total HBM-byte savings nor MI210 timings; the 16-byte table is cacheable. Reduced instruction count/latency may matter more than HBM bandwidth. VGPR allocation thresholds determine resident waves; a small increase can lower occupancy. Preserve BF16 scalar fallback and unaligned memcpy loads until gfx90a compilation establishes resources. No new LDS staging is introduced, so 64 KB LDS is not the first constraint. MXFP4 remains software decode: MI210 has no native FP4/FP8. Two GPUs replicate per-device effects, not automatic 2× acceleration across PCIe.

EPYC 9655 Zen 5 AVX-512/VNNI/VPOPCNTDQ is not changed by this HIP file. A CPU lookup transformation requires its own consumer and compiler evidence; no CPU performance result is supplied.

### intake-3982 — #34472 VNNI

The exact patch is shared `tiled_run_micro_vnni_8x16`: unsigned src0 weight broadcasts against signed src1 codes via vpdpbusd, cbase activation hoist, scale broadcast and `TILED_MICRO % NG == 0` assertion. IQ2_XXS/IQ2_XS/IQ1_M percentages are model results through this shared backend, not patches to the three champion vec-dot functions in quants.c. The tiled backend is absent at b50185a54; local IQK matrix dispatch must be mapped separately before estimating a port (D02-A2).

Independent compile check: old `_mm512_set1_epi32((int)*p)` and new `_mm512_broadcastd_epi32(_mm_loadu_si32(p))`, two extern-C functions from stdin, compiled with `-O3 -mavx512f -mavx512vnni -S -x c++ -o - -`. Every compile used `nice -n 19 taskset -c 20-23`. GCC 15.2.0 generated `vpbroadcastd (%rdi), %zmm0` in BOTH functions. `/opt/rocm/llvm/bin/clang++` AMD Clang 18 generated `vbroadcastss (%rdi), %zmm0` in BOTH, replicating identical 32-bit payload bits. Thus Clang folds the load too, although the mnemonic is not vpbroadcastd in this isolated probe. An initial Clang -march=znver5 request was rejected (installed compiler supports through znver4); explicit ISA flags produced the successful check. This is assembly inspection, not a full-kernel timing or exact Zen 5 scheduling benchmark.

The author's Windows MSVC ABBA r=10/t=10 and equal IQ2_XXS perplexity are useful but do not establish Linux EPYC 96C NPS4 gains. Compiler, backend, cache sizes and placement differ. At ~485–539 GB/s all-node DDR5 bandwidth, decode can stay bandwidth-bound while prefill benefits from vector scheduling, consistent with near-zero reported tg128 changes. GCC/Clang can simplify constant division/modulo already; inspect full loops before assuming a hoist gain. MI210 is unaffected by this CPU file; in CPU-expert offload only an accelerated CPU share changes whole-step time, with PCIe/GPU synchronization remaining.

### intake-3983 — #34498 phase precision

Champion HIP `rope.cu:113`, `:282`, `:413` retains powf/float phase. Fused helper `:742–773` hoists the exponent but still uses float phase; state/launch sites at `:998`, `:1067`, `:1295` need propagation too. CPU `ops.cpp:10413–10433`, `:10558–10578`, `:10813` retains float scale/recurrence/cosf/sinf. Its local AVX512 cache `:10463–10544` has a double range reducer, but forms te[] from float theta/scale at `:10480–10488`. Range reduction cannot restore phase bits already lost. Changing scalar rope_yarn alone leaves the fast cache inaccurate. Fused CPU call sites `:11084`, `:11170–11182`, `:11396` also matter (D02-A3).

Independent arithmetic illustration: Python3 struct.pack/unpack rounds each scalar phase recurrence operation to binary32; n_dims=128, 64 pairs, bases 10^4/10^6/10^7, no YaRN/frequency factors; compare sin(theta) with sin(position*base**(-2*i/128)). At position 1,048,576, max absolute sine differences are 0.0912629629 / 0.0390780071 / 0.0128940013; at 2,097,152 they are 0.180981144 / 0.164384223 / 0.0260475251. This is deterministic arithmetic reconstruction, NOT compiled ggml/HIP, model quality or timing. Python/libm exponent rounding need not reproduce production powf exactly. Existing 1M NIAH passes can coexist with phase error.

Upstream host-double log2 splitting, double-float exp2 table/polynomial and Cody-Waite reduction preserve phase before sincosf. CPU retains double through trig. A 72-bit split 2π constant is not 72-bit overall precision. Integer position→float is exact at 1M/2M, not arbitrary >2^24 positions. Added tests cover NORMAL/NEOX/MROPE/IMROPE; local VISION, backward/set-rows, fused/in-place variants, factors, YaRN ramps and BF16/F16 outputs need the same independent oracle. Tight ROCm tolerance in test code is not an AMD execution receipt.

MI210 has full-rate FP64 arithmetic, unlike the RTX report's 1/64-FP64 premise. Native FP64 can avoid dozens of error-free FP32 operations/table live ranges, but double values consume two register words and FP64 exp/trig library cost is not promised by ALU throughput. Compare actual native-double phase/reduction/trig and double-float on gfx90a wave64, observing VGPR/spills/occupancy and kernel time (D02-A4). There is no large LDS tile; 64 KB LDS is not the main limit. Full-rate FP64 alone does not prove a winner. CPU double trig amortizes across heads via the cache, but replacing the champion AVX512 approximation has a measurable cost. NPS4 and ample DRAM bandwidth cannot fix arithmetic error.

The author's consumer rope_df timings already show overhead versus float (e.g. 46.20→57.29 us at f32 [128,64,512,1]); absence of FP64 instructions is not absence of cost. The source establishes no 2M quality or model perplexity result.

### intake-3984 — #34480 scratch and bounded rebuild

`git show 1be833704` and champion prove: indexer V dimensions zero (`llama-memory-hybrid-idx.cpp:59` region); query-chunked score→top-k (`qwen4exp.cpp:1128` onward, default 256, 64Mi-element threshold); GPU direct-sparse mask elision (`:1308` onward), skipping full FILL/SET_ROWS/ADD masks with src[5]/src[6] recognition in `qsa-sparse-plan.h:106`. This is not a generic selected-row vec retry. `qsa-sparse.cu:1469–1475` split scratch is sized by output rows (heads×queries×streams) and splits, not full-cache K/V conversion. Keep allocation classes separate.

Champion `fattn.cu:2080–2174` already routes indexed quantized vec without K/V/mask copies; `:2213–2242` has GQA-verify in-place reads including mixed Q8_0/Q4_0. Planner input explicitly considers QSA presence, types, query count and layout. Preserve these routes, asymmetric KV and sentinel guards instead of copying upstream dispatch. Handoff `kernel-champion-and-promotion.md:402` records v13.1 FA_ROWS and -1-row guards. Its earlier FAROWS profile `:226`/`:232` (~0.13% gather share on 27B np4 ~20.8k) cannot dismiss a different model's long-context capacity ceiling.

The remaining rebuild gap is distinct: local `idxk_plan` computes n_rc=n_blocks-idxk_c at `qwen4exp.cpp:976–981`; `:1057–1077` gathers/pools/norms/rotates all rebuilt blocks before query chunking. If invalidation resets idxk_c, peak intermediates scale with rebuilt blocks. Upstream's kpool_cache/new_pool_flat/new_pool_rep interfaces do not exist at this champion, nor does glm5-next.cpp. Adapt the bounded-rebuild principle; missing plumbing is implementation cost, not a decline reason (D02-A5).

For uncovered generic row-list prefill paths, #34480 can avoid full-cache conversion with >1 query and enables the two-column row-list vec variant. It does not eliminate output split/combiner scratch. Retry follows the existing no-pipeline-parallel retry; success leaves a process-global env override. `LLAMA_FATTN_VEC_ROWS_FORCE=0` is not a hard opt-out because retry overwrites it with 1. Context-scoped policy is needed if adapted, to avoid cross-context leakage (D02-A6). No assertion that every champion prefill route still suffers this allocation is established without graph/reserve tracing.

Each MI210 has 64 GiB HBM; capacity is separate from ~1.6 TB/s throughput. Two GPUs are not one freely pooled 128 GiB cache; record residency/split/PCIe costs. Vec fallback can exchange prefill speed for fit; 3090 table pp512 is lower at 327680. EPYC CPU attention is unchanged by the CUDA retry, but graph-side re-pool chunking can bound CPU RAM intermediates/cache working sets. Its 1.13 TB DDR5 capacity does not prove no benefit; extra graph nodes and reduced parallel efficiency need checks. Validate CPU/HIP chunked versus unchunked sequence edits, tails, ordering, sentinels and stream isolation (D02-A7).

## Lane and orchestrator reconciliation

The four requested lane handoffs were inspected for objectives and matching work. `kernel-champion-and-promotion.md:23` records v13 sealed/double-green including 1be833704; `:402` records v13.1 GPU sealed awaiting CPU/cutover. Historical top summaries are older. Use the operator-pinned source, without asserting a live cutover. `cpu-decode-roofline-program.md:13` requires commit plus launch recipe; `:519` records independent #33664 CPU FA, not this tiled GEMM. `kv-cache-program.md:495–507` covers asymmetric QSA KV/CPU mask elision, not bounded edit rebuilding. `long-context-program.md:170`/`:289` records S1 1M Qwen4 NIAH and a 1.5M request rejected by training-context clamp without YaRN. Keep allocation, arithmetic and quality gates separate. No boxes were modified.

Orchestrator inspection: `/mnt/raid0/llm/epyc-orchestrator` HEAD `ab2f9aa3d4b846f13a7042b91bd273bdfcd53091`, limited to src/features.py and orchestration/model_registry.yaml. Registry `:1–14` declares a generated runtime view compiled 2026-12-03; `:29–31` uses kernel-store binary paths; `:47–52` carries default context/slots/FA/ubatch; `:509–510` passes context to the launcher. No evidence there implements these kernel algorithms or resolves their math/scratch. This is not a fresh master-registry or live process audit. A larger context flag cannot fix RoPE precision; serving activation stays in the owning lane after validation.

## Tier-2b adversarial pass

Independent evidence comprises pinned champion code comparison, absent-path checks, Linux GCC/Clang isolated assembly and the scoped binary32 reconstruction. None independently reproduces the performance tables. All gfx906, MSVC and consumer-GPU performance numbers are author reports. #34534 has zero saved comments; #34472 has a bot notice and maintainer cc, not reproduction. #34498's author comment explains joint CPU/CUDA reference changes; the bot discusses formatting/backend scope. #34480's author repeats test/load claims after a bot style notice. No independent MI210/EPYC execution appears in these saved comments.

Counterevidence is specific: already-packed MMQ/MMVQ; absent tiled consumer; equivalent Linux broadcasts; rope_df overhead versus float; no 2M/model-quality proof; existing S1 allocations fixed; still-unbounded n_rc member gather. No GPU measurement, full-kernel timing or HIP resource audit ran here. No exhaustive IQK dispatch analysis or complete review-thread capture is claimed. No source was dismissed for missing software. Every operational opportunity below has an owning-lane proposal.

## Derived-Actionables Ledger

Proposals only: no handoff/index/intake mutation. A3's oracle is shared by A4; A7 supplies boundary/rebuild tests for A5/A6, not duplicate implementations.

| ID | Intake | Proposed owner | Posture | Action and reason |
|---|---|---|---|---|
| D02-A1 | intake-3981 | `handoffs/active/kernel-champion-and-promotion.md` | primitive-now | Adapt packed table16 to champion convert.cu and IQ4_NL GET_ROWS; retain unaligned-safe loads and BF16 fallback; separately estimate IQ4_XS/MXFP4 GET_ROWS enablement. Scalar table lookup remains; gate exactness and gfx90a resources before timing, without assuming native FP4. |
| D02-A2 | intake-3982 | `handoffs/active/cpu-decode-roofline-program.md` | cheap-screen-now | Map executed IQ2_XXS/IQ2_XS/IQ1_M matrix consumers and compare full-loop compiler output for excess GPR broadcasts/address arithmetic; estimate tiled-backend integration separately. Isolated Linux broadcast forms are equivalent and tiled kernel is absent. Stop the optimization arm on equivalent ISA or absent consumer, while preserving the explicit integration estimate. |
| D02-A3 | intake-3983 | `handoffs/active/long-context-program.md` | primitive-now | Add independent double phase/rotation oracle at 1M and 2M; adapt CPU double generation through scalar, MRoPE, AVX512 fast cache and fused callers without narrowing phase to float. Double range reduction cannot recover bits lost in float phase generation; share oracle with A4. |
| D02-A4 | intake-3983 | `handoffs/active/kernel-champion-and-promotion.md` | primitive-now | Prepare native-FP64 and double-float gfx90a RoPE variants including champion fused implementations; compare precision/resources before timing. Full-rate MI210 FP64 removes consumer arithmetic-throughput premise, but transcendental cost, registers and occupancy still need comparison. |
| D02-A5 | intake-3984 | `handoffs/active/kv-cache-program.md` | primitive-now | Bound champion rebuilt-block gather/pool/norm/RoPE after sequence remove/copy/restore, preserving idxk cache, stream isolation and ordering. Query chunking in 1be833704 does not bound earlier n_rc gather. Adapt upstream principle to local interfaces; verify CPU/HIP against unchunked reference. |
| D02-A6 | intake-3984 | `handoffs/active/kernel-champion-and-promotion.md` | cheap-screen-now | Trace reservation/dispatch bytes for generic non-QSA row lists with quantized/asymmetric KV and prefill/verify query counts; prepare per-context fallback only for demonstrated uncovered full-cache conversion routes. Local QSA direct sparse and zero-copy FA_ROWS already cover major cases; allocation-failure injection must demonstrate a gap before retry. Avoid process-global environment mutation. |
| D02-A7 | intake-3984 | `handoffs/active/kv-cache-program.md` | primitive-now | Translate one/all/empty selected-row and top-k boundary cases to champion interfaces; add chunk tail and forced edit/re-pool equivalence cases. Preserve -1 sentinel, duplicate-row semantics, asymmetric Q8_0/Q4_0 and multistream isolation; short greedy parity does not cover rebuilds. |

### Bounded gates for proposed work

Freeze source/toolchain/build manifests, raw inputs, baseline b50185a54, candidate patch, env/types/shapes/threads/slots/context, outputs and complete invalid/failure/abstention denominators before each empirical screen. Confirm after tuning on independently generated held-out shapes/inputs. Pin every build/pytest/ruff command with `nice -n 19 taskset -c 20-23`; CPU benchmarks also require lane memory-bandwidth preflight and declared placement. No model benchmark was launched in this dive.

- A1: exhaustive nibble/alignment/scale/destination exactness, targeted COPY/GET_ROWS tests, then gfx90a resources. Drop at first correctness/spill/occupancy failure. Only repeatable kernel-time gain beyond paired variation supports speed; stop after held-out confirmation. Establish an executed consumer's step share before a model A/B.
- A2: source/consumer and full-loop assembly first. Equivalent ISA stops the optimization arm; backend integration remains an explicit estimate. Non-equivalent loops need exact-output tests before ABBA pp/tg; no extrapolated 19% target.
- A3/A4: fixed positions 65536/262144/1048576/2097152 plus held-out adjacent/random positions/factors, NORMAL/NEOX/MROPE/IMROPE/VISION, YaRN, fused/set-rows/backward. Compare every arm against independent double formula, not just CPU/GPU agreement. Require upstream-style F32 max rotation error <1e-5 and strict baseline backend NMSE; output-quantized types need justified bounds. Reject before timing on first failure. Passing arms report time/resources; select by precision then measured cost. Model perplexity/KLD and long-context retrieval are later quality gates. Equality to inaccurate float output is not the correctness criterion.
- A5/A7: chunk0/reference versus 1/small/tail/default, A/A repeats, no-op edit and forced invalidation after copy/remove/restore at synthetic 1M/2M cache shapes, multiple streams/asymmetric KV. Compare raw pooled keys, norm/RoPE output, selected indices and final attention. Peak intermediate bytes must track cap, not rebuilt-block count; include graph-node capacity and zero-work cases. Stop at first mismatch; confirm with held-out edit replay before model timing.
- A6/A7: freeze QSA/generic row-list × decode/verify/prefill × Q1/2/>2 × F16/quantized/mixed KV × empty/one/all/-1 row matrix. Allocation-failure injection and A/A no-failure controls must show scoped retry and no context leakage; inspect graph bytes and actual route. If already bounded, close that arm as covered. Otherwise require strict parity plus capacity witness before time measurements; record slower prefill as the capacity tradeoff.

## Dive-Surfaced Sources List

Exact observed URLs only; proposals for expansion, not new verified intake entries. Decline means duplicate semantic/reference coverage, not technical inapplicability.

| URL | What it settles | Bearing intake | Recommendation | Observed file |
|---|---|---|---|---|
| https://github.com/ggml-org/llama.cpp/blob/767a4df74d7c5d7e955d7d202c815fe5b9401318/ggml/src/ggml-cuda/vecdotq.cuh#L1407 | Prior helper use and ancestry distinguishes reuse from classic-dequantization expansion. | intake-3981 | ingest-and-dive | `06_llamacpp_34534_pr.json.txt` |
| https://github.com/ggml-org/llama.cpp/commit/9a0a0c97b0614a1ac773eb3f7a5e36392bb3fea5 | Exact upstream baseline and tiled-backend ancestry needed to attribute reported gains. | intake-3982 | ingest-and-dive | `07_llamacpp_34472_pr.json.txt` |
| https://github.com/jquesnelle/yarn | Ramp/interpolation already referenced by code; retain reference without duplicate standalone intake. | intake-3983 | decline | `08_llamacpp_34498.diff.txt` |
| https://github.com/jquesnelle/yarn/blob/master/scaled_rope/LlamaYaRNScaledRotaryEmbedding.py | Exact oracle semantic reference; no separate new performance claim warrants duplicate intake. | intake-3983 | decline | `08_llamacpp_34498.diff.txt` |

## Validation and execution boundary

Companion JSON: four FULL/dive-verified entries, one exact 40–240-character extracted anchor per source claim, seven uniquely owned actionables and four observed URLs. Exact manifest URL equality, quote containment, claim coverage, category/verdict membership, raw diff hashes, lane pin and this final line were checked locally. No anchor hashes/marks generated. This validates staged artifacts, not the untouched central index or a kernel promotion. No production/experimental source tree, handoff, intake index, research-session state, git index, commit or remote was changed.

Next: owning intake session reviews D02-A1–A7 and applies approved operational rows to their declared handoffs.
Artifact audit: clean
