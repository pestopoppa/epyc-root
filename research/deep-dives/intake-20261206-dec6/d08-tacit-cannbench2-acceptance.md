# d08-tacit-cannbench2-acceptance

Dive date 2026-12-06. Entries: `tacit` (intake-3585), `cannbench2` (intake-3591). Operator items 9 and 13 (CANN Bench 2 part). Lane head `5d731fe`. Hold `op-ak-hold` is launch-only (`handoffs/active/holds.yaml`), so everything below is design or offline gate work, no loop launch.

## Entry 1: tacit (Tacit Research blog, 2026.12.04)

Read FULL (body, example, results, limits, 12 footnotes). Vendor blog, YC-backed company, no code or proofs linked (NOT-FOUND-IN-SOURCE; two searches found only a Substack restatement dated 2026-12-05).

### Claim table

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | One statement, fixed before the agent starts, same for every function | CONFIRMED, narrowed | "fixed before it starts ... same for every function". It is one-directional: for every state where the original returns, the rewrite returns with a related state. Says nothing about calls where the original does not return. |
| 1 | Kernel re-check on exact bytes, byte checks, constant-time checker, build-matched loader | CONFIRMED, narrowed | Build-match mechanism not described. Constant time only for call-free functions without vector instructions. |
| 2 | Simulation relation with fallback for loop rewrites | CONFIRMED, narrowed | Used only for functions that call other code; call-free crypto uses pre/postcondition proofs that are not part of the statement. |
| 3 | unzip 1.61x, ICU 1.28x, libsignal 1.13x, 1.33x average | CONFIRMED, narrowed | The 1.33x is the three-program average (operator brief put it inside the libsignal parenthesis). Four of six accepted rewrites sped up. |
| 4 | s2n-bignum 1.04-1.34x; +1.05-1.06x over vendor fast versions on five | PARTIAL | 1.04-1.34x is vs AWS reference; AWS `_alt` beat the agent on 8 of 10; further gain only on five `_alt` starts; four within noise, one unproved. |
| 5 | Limits | CONFIRMED | See below. |

### Answers to the settle list

- What is quantified: all machine states s (every program the function could sit in, every behaviour of called code). Formally, for all s, if the original takes s to t1 then the rewrite takes s to some t2 with t1 related to t2.
- What "same" covers (footnote 7): result registers, registers the function must preserve, stack pointer, memory outside the function's scratch space, and the record of system calls. Calls to other code are black boxes with the same arguments in the same order. Footnote 8: statements compose across several rewritten functions if the rest follows the calling convention.
- Who fixes it, when: fixed before the agent starts and identical for every function; the blog lists "the fixed statement" in the trusted base (footnote 6), so Tacit fixes it. It is not agent-written.
- What Lean checks: from scratch, the proof against the statement filled in with the exact bytes of the rewrite. A second check confirms the patch writes exactly those bytes. Byte checks confirm return-address signing, branch landing pads, stack-overflow protection.
- Loops and fallback: matching points are entry, each call, return, loop head. Relation at a loop head is the invariant; one pass preserving it covers the loop. ICU: only the loop changes, original instructions run elsewhere, and a failed cheap check jumps back into the original code.
- Constant time: a checker proved correct in Lean confirms no branch on secret data and no secret-selected address. Covers branches, memory addresses (cache behaviour) and division inputs (footnote 4). Call-free functions only, no vectors, no speculative execution.
- Loader: patches at start after confirming it is the exact build the proof is about. Mechanism NOT-FOUND-IN-SOURCE. Footnote 5: with build access the rewrite could be substituted into assembly before linking.
- Speedups and baseline: whole-program timing against the best of several builds made with different compilers and flags; all on AWS Graviton4; inputs differ from those the agent saw. unzip 1.61x (1 function), ICU 1.28x (1), libsignal 1.13x (2). Method: each version 11 runs alternating with an original-vs-original control; counts only if gain exceeds the control's by twice the run-to-run spread.
- s2n-bignum: ten routines timed alone against AWS reference, 1.04x to 1.34x, mostly schoolbook instead of Karatsuba. AWS default optimized versions run 0.87-1.00x of reference on Graviton4 and all ten rewrites beat them; `_alt` beat the agent on 8 of 10; from `_alt` starts +1.05-1.06x on five, constant-time proved; other four within noise; tenth not proved.
- Limits: one function at a time; only bytes the original touches (no read-ahead); no jump tables, direct syscalls, recursion beyond tail calls, unwinding; single thread, no signals (signal rule argued not proved); Arm64 Linux, one processor.
- Released artifact: none linked. Commercial bias: company blog, self-timed on one machine, no replication.

### Performance principles and hardware

| Principle | MI210 (gfx90a) | Zen 5 (EPYC 9655) | Port cost |
|---|---|---|---|
| Guarded specialization: fast path under a cheap runtime precondition, fallback into the original | Works (dispatch guards on shape, alignment, pointer aliasing) | Works | Already common in ggml dispatch |
| Compiler cannot assume what the agent can validate at runtime (writable CRC table checked, aliasing through a stack slot) | Works for LDS/global aliasing facts via restrict/guard | Works | Per-kernel |
| Fixed acceptance statement instantiated on exact artifact bytes | Works as a file-hash gate | Works | Small (gate work) |
| Lean proof over ISA semantics | Blocked: no GCN/CDNA semantics (TensorLean is PTX only per the Dec 5 W1-I dive) | Blocked: x86 only "planned" | Research project |
| Equivalence by bitwise differential test | Works only when reduction order is kept; f16/bf16/f32 MFMA accumulation is not associative so split or traversal changes bits; int8 MFMA with i32 accumulate is exact (Dec 5 W3-A) | Same for AVX-512 horizontal reductions and split-KV chunking that depends on thread count | Small |
| KLD/NMSE equivalence | Works as the numeric tier | Works | Exists (autokernel-loop.md:L394) |

### Lane state versus Tacit's rules

Already present (all `@ 5d731fe`):
- Bit-identity gate against the anchor via `test-backend-ops`, repeated for races, plus model identity (`autokernel-akx-program.md:L213-L217`); position-invariance and determinism knobs (`autokernel-loop.md:L359-L368`).
- Per-box pre-stated KEEP and stop rules (`autokernel-loop.md:L349`, `L394`: "KEEP iff ... KLD <= 0.003").
- Footprint check: AK_GUARD_BANDS receipt required on ROCm legs (`autokernel-akx-program.md:L387-L388`).
- Source hardening: no added `_Pragma`/omp/macro lines (`autokernel-akx-program.md:L220-L221`).
- Environment witness for recipe keys (`autokernel-akx-program.md:L186`); execution/request digests (`L148`); SHA256SUMS and PROVENANCE on store images (`L18`).
- Boundary and race canaries (`autokernel-akx-program.md:L49-L52`), proved by seeded faults; MI210 arm PASS 2026-12-04, CPU arm pending.

Missing: a machine-checked per-task acceptance file hashed before the planner runs (the statements are box prose); a check that the correctness leg and timing leg assert the same artifact digest (unknown, needs a read on the host); an A-vs-A control with a 2x-spread significance rule is covered by the lane's A/A floors (`autokernel-akx-program.md:L62`), so not missing. The Dec 5 actionables D5-W3A-03/05 (cross-config reduction-order canary, output-location canary) do not appear in the handoff text at this head.

## Entry 2: cannbench2 (arXiv 2612.04382v1, 29 Nov 2026)

Read FULL including Tables 1-12, Figures 1-4 captions, Appendix A and B. Authors: Huawei staff plus Nanjing University. Benchmark for Huawei's hardware, self-run leaderboard: commercial bias, no replication. Credibility score 1 (recency +1, major lab +1, commercial bias -1, not peer reviewed).

### Claim table

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | 60 operators, 21 new, 20 public + 80 hidden | CONFIRMED | Abstract; new split 1/8/7/5 over L2-L5; tiers 2/13/27/13/5; 1,200 public, 6,000 total; 910C scores 58 ops / 1,160 public cases. |
| 1 | Scored against analytical time anchors | CONFIRMED, narrowed | Theoretical T_HW, NPU re-measurement outstanding. |
| 2 | Hardware 910C/950 | PARTIAL | 910C, 950PR, 950DT; 950DT bandwidth nominal. |
| 3 | Restricts built-in kernel calls, rotates input addresses | PARTIAL | Whole builtin tree disabled; rotation in perf phase since July 2026; much more in the contract. |
| 4 | Concrete cheating behaviours | PARTIAL | Classes only, no counts. |
| 5 | Headline model results | PARTIAL | None for season 2; season-1 leaderboard and KOPE only. |

### Answers to the settle list

- Operators: 60 over L1-L5 = 2/13/27/13/5; retained 39, retired 14 (six of eight L1), new 21 (L2 1, L3 8, L4 7, L5 5). Categories of new: fused (attention residual, FFT conv, selective scan, fused causal conv1d, linear cross entropy, FlashAttention backward), quantization (`dynamic_mx_quant` FP8/FP4 with E8M0, 950-only; `q4_0_dequant_matmul` GGUF Q4_0, all targets), state-space and recurrent, MoE and hyper-connection grads, paged-KV and embedding/hash-table paths, five L5 cores.
- Cases: each operator 20 public (ids 1-20) and 80 hidden (ids 21-100). Public family varies shape, rank, dtype, value range, alignment (non-512 B aligned innermost extents on 56% of primary inputs suite-wide), attributes; sizes 4 to 6.8e8 elements.
- Anchors: T_HW = min over implementation choices of the max over six concurrent units (cube, vector, mte1, mte2, mte3, fixp). Baseline T_b = min(max(3 T_HW, tau_floor), T_prac). Per-case score at or above the limit (Eq. 2) = (T_b - T_HW) / ((T_c - T_HW) + (T_b - T_HW)); optional log form (Eq. 3). Below the limit: min(T_HW/T_c, 3). Operator = 100 x [0.05 compile-run share + 0.05 all-pass bonus + sum over cases of accuracy-pass x (0.20 + 0.70 x score) / N], capped at 120. Worked example: all baselines hit gives 65 points.
- Target hardware: Ascend 910C, 950PR, 950DT.
- Anti-hacking rules and the behaviour behind each:

| Rule | Motivating behaviour in source |
|---|---|
| Dispatch-layer guards, CPU-offload interception (June 2026) | Tasks "solved" by dispatching to vendor built-in kernels or offloading to CPU |
| Whole builtin kernel tree disabled, harness's own warmup and cache-clean kernels (July 2026) | Blocklist upkeep; submissions could impersonate harness helpers |
| Perf-phase input address rotation (July 2026) | Caching keyed on `data_ptr()` |
| Contract (Nov 2026): at most one host-device copy per call, metadata only; no tensor-API pre/post-processing outside the kernel; no empty/no-op kernels; no input-address caching; no monkey-patching timing/sync/profiling; no impersonated harness kernels; identical semantics in accuracy and performance phases | Underspecified submission behaviour; manual review supreme, scores voidable retroactively |
| Output-dtype contract gate | Wrong-precision (upcast) outputs passing a lenient comparison |
| Fresh-input second trial (default for published numbers), residency guard, zero whole operator incl. bonus on suspected CPU fallback, attribution review for score > 1 | Cached or fallback results; beyond-limit results more likely an anchor defect |
| Cap cut 10 to 3; baseline-independent breakthrough branch | Poles near the limit let small breakthroughs explode and larger ones score zero |
| Hidden sets reviewed adversarially | Generated hidden sets of five new operators degenerate, replaced before release |
| Content-addressed manifest, frozen archives, seasonal rotation | Leakage of hidden distributions over a season |

- Headline results (all season 1): top-20 910C pass 100% L1/L2, 97.5% L3, 91.2% L4 public accuracy; 14 of 197 pass all 1,060 public cases; best solution 4.2x T_HW geometric mean (top-20 median 12x; 950PR 3.6x; 950DT 3.1x). Leader public 4,362.8 vs hidden 4,203.4 (-3.7%), top-three order kept. KOPE with GLM-5.2: 897/1,060 (84.6%) vs CANNBot 613 (57.8%). Runner 5.02x speedup on 20 cases, two cards.

### Performance principles and hardware

| Principle | MI210 | Zen 5 | Port cost |
|---|---|---|---|
| Analytical per-case time anchor as max over units | Works: Tsol = max(bytes/BW, flops/peak) per op; lane has the bandwidth term only (`autokernel-akx-program.md:L31`) | Works, same | Small |
| Difference-form score | Already identical: lane S = 1/(1+(Tk-Tsol)/(Tb-Tsol)) equals Eq. 2 with Tb the champion | Same | None |
| Beyond-limit result = anchor defect, hold for review | Present as BOUND-AUDIT and SUSPECT (`autokernel-loop.md:L490`) | Present | None |
| Input address and alignment rotation | Missing; matters for small ops against 8 MB L2 and for pointer memoization | Missing; matters against 32 MB L3 per CCD | Small |
| Whole-library ban or kernel-name allowlist | Missing; rocBLAS routes are legitimate incumbents (`autokernel-loop.md:L552`) so per-task | Missing; external call-target diff | Small |
| Hidden cases | Missing | Missing | Small |
| Blocked: Ascend C kernels, FP4/MX tasks | Not runnable on gfx90a (no FP8/FP4 hardware); packed-FP4 byte-equality comparison idea transfers to Q4 formats | Not runnable | n/a |

## Derived-actionables ledger

All owner `handoffs/active/autokernel-akx-program.md#track-autokernel-cross-workload-keep-gate` unless noted. Design and offline work only (hold is launch-only).

| ID | Gate addition | Decision it changes | Smallest probe | Disposition |
|---|---|---|---|---|
| D6-D08-01 | Per-task acceptance file (tier EXACT or NUMERIC, case-set hash, write extents, allowed reduction-order change, allowed dispatched kernels, significance rule), hash recorded before the planner runs, planner cannot write it | Bitwise vs KLD judged before the search, not per-box prose | Retro-write for the 8 P6 ops, replay the 211-case MI210 receipt, 0 false rejects, self-edit refused | task |
| D6-D08-02 | Byte-pinned artifact: same sha256 of code object or library in correctness leg and timing leg | Whether correctness evidence covers the timed binary | Host read of gates/run, then replay 117 recorded keeps | task |
| D6-D08-03 | Rotated input addresses and base-pointer alignments in op-level perf mode and canary cases | Whether fixed-buffer op screens are trusted (`L224-L229`) | Champion-vs-champion on 8 P6 ops, fixed vs rotated, offsets +0/+4/+16/+64 | task |
| D6-D08-04 | Banned-call and dispatch allowlist scan (kernel names from trace; `nm -u` diff on CPU) | Whether rerouting to a vendor library counts as a kernel win | 3 seeded cheats (rocBLAS call, host compute with memcpy, pointer memo), 3/3 flagged, 0 false flags | task |
| D6-D08-05 | Hidden gate cases (seeded generator, evaluator-held seed, degeneracy check) | Whether visible case sets can be overfitted by the planner | Hidden shapes for P6 ops; compare seeded-fault catch rate visible vs hidden | task |
| D6-D08-06 | Compute term in Tsol for compute-bound ops | Whether S is meaningful on prefill GEMMs | Host read of `sol_score.py` | monitor |
| D6-D08-07 | Guarded fast path with fallback recorded as planner seed | Guarded route vs full-domain equivalence | Knowledge note | knowledge-only |
| D6-D08-08 | Lean/Arm64 proof tooling for HIP or AVX-512 | Closes the proof option | none; recheck at next intake | decline |

## Dive-surfaced sources

| URL | Bears on | Settles | Recommendation |
|---|---|---|---|
| https://arxiv.org/pdf/2607.20518 | cannbench2 | Season-1 harness defenses and anchor design | ingest-and-dive |
| https://arxiv.org/html/2610.30188 | tacit | Possible related agentic verified optimization work (title only) | ingest-and-dive |
| https://highlearningrate.substack.com/p/faster-code-checked-in-lean-2026 | tacit | Restatement only | decline |
| https://deepmind.google/documents/36/Formal_Verification_of_Signal_4.pdf | tacit | Arm64 Lean model base | decline |
| https://arxiv.org/pdf/2610.31034 | cannbench2 | CANNBot-CAKE baseline | decline |

Also cited inside the CANN paper but not fetched, ids only: arXiv 2609.22220 (mutation analysis of GPU-kernel benchmark oracles), 2607.16241 (KernelBench-Verified, six residual hacks), 2603.19173 (SOL-ExecBench, 14.5% rejected); candidates for ingest.

## Verbatim excerpts

SOURCE-QUARANTINE
url: https://tacitresearch.com/blog/proved-faster-machine-code/
retrieved UTC: 2026-12-06T10:05:02Z
sha256: ab36722ebe69
"The statement the agent proves is fixed before it starts, and it is the same for every function. Roughly: on any call the original function handles, the rewrite returns the same results, leaves memory in the same state and makes the same system calls."
END SOURCE-QUARANTINE

SOURCE-QUARANTINE
url: https://arxiv.org/abs/2612.04382v1
retrieved UTC: 2026-12-06T10:04:48Z
sha256: 1edd4411b042
"Dispatch-layer guards (June 2026): interception of CPU offload and of answering tasks via C++ builtin operators ... perf-phase input address rotation defeats data_ptr() -keyed caching."
END SOURCE-QUARANTINE

Artifact audit: clean
