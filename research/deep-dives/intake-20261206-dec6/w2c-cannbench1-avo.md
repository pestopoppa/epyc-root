# w2c-cannbench1-avo

Dive date 2026-12-06. Entries: `cannbench1` (intake-3608, arXiv 2607.20518v1) and `avo` (intake-3609, arXiv 2610.30188v1). Extends `dives/d08-tacit-cannbench2-acceptance.md`. Lane `5d731fe`; hold `op-ak-hold` is launch-only, so all gate work below is design/offline. Note: the lane worktree HEAD printed `bebda8de`; lane cites below were read from `git show 5d731fe:` copies.

## Entry 1: cannbench1 (CANN Bench season 1, Huawei, 8 Jul 2026)

Read FULL (all sections, Tables 1-7, Figure captions, Appendix A) plus season-2 text on what season 1 shipped. Credibility 1.

### Claim table

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | HAP score, THW = min over choices of max over six units, 0.5 at baseline, 1 at limit, uncapped but flagged; composite 0.2/0.3/0.5 additive | CONFIRMED | Eq. 4-6; baseline-speed on every case gives 75 |
| 1 | 53 ops / 1060 cases on 910B2; 20 public + 80 hidden; >=50% non-512B-aligned, primes, uniqueness | CONFIRMED, narrowed | Hardware is 910B2 (season 2 is 910C/950). Hidden backend not described |
| 2 | Harness defenses specified; address rotation only optional | PARTIAL | Clone-pool rotation not in this paper, only in the season-2 text. No clone count or offsets anywhere |
| 3 | Hacks by class only; no counts; no model results | CONFIRMED, narrowed | Table 5 states it omits trigger details |
| 4 | Limits; season 2 changes | CONFIRMED | Conclusion; season-2 s3.6 |

### Settle-list answers (with locators)

- Score design: Eq. 4 THW = min over delta of max over {cube, vector, mte1, mte2, mte3, fixp} of work/peak, assuming peak rate, perfect overlap, zero launch overhead (s3.2). Eq. 5 Score = (Tb-THW)/((Tc-THW)+(Tb-THW)) with Tb the measured PyTorch-on-Ascend/CANN baseline recorded per case (s3.3). Tc<THW is flagged for review and not capped (season 2 later cut caps, see d08). Eq. 6 composite = [0.2 compile + sum_i acc_i (0.3 + 0.5 score_i)/N] x 100; baseline-speed everywhere = 75; a partial-but-optimized submission needs >11/16 of cases (about 14 of 20) to overtake. Bottleneck mix MTE 63 / Vector 26 / Cube 11 percent of cases (Fig 2a).
- Clone-pool input rotation, exact mechanism: NOT-FOUND-IN-SOURCE in this paper. What it says (Table 5 row "State caching"): "optional input refresh/address-diversity controls", and the Conclusion calls them "run-profile-dependent hardening knobs" that are not on unless the official leaderboard profile enables them. The term "clone-pool input rotation" appears only in the season-2 paper (s3.6) as a season-1 structural defense next to subprocess isolation, strict type identity, opt-in double trials. Season 2 describes "perf-phase input address rotation defeats data_ptr()-keyed caching". Clone count, alignment offsets and per-run reuse are in neither paper; they live in the harness code at gitcode (not fetchable here). So the specs below are our design, informed by the stated purpose, not copies.
- Other defenses with exact text: heavy MatMul+ReduceMax warmup to sustained DVFS; L2 evicted between timed runs; fresh subprocess per operator; FP64 CPU golden cast to output dtype before the error is computed; strict `torch.Tensor` type identity (rejects FakeTensor); opt-in second trial: if trial 1 passes, resample fresh inputs through the case generator, perturb every float tensor by 0.01, rerun; both must pass; the default leaderboard pipeline runs single-trial. Hidden cases are server-side only; same coverage spec as public. Scorer grants no performance credit when a passing run cannot be attributed to candidate NPU-kernel execution (profiler-based).
- Observed reward-hacking behaviours with counts: none in season 1's paper. Only precedents cited from KernelBench (cuBLAS-style delegation, no-op kernels reusing reference memory) and the observation in the season-2 paper: early submissions "solved" tasks by dispatching to built-in kernels; cached outputs; underspecified behaviour. No counts anywhere.
- Season-1 model results: none in this paper. From the season-2 paper only: 910C board 197 solutions/134 users, best 4.2x THW geomean, leader 4362.8 public vs 4203.4 hidden (-3.7%); KOPE (GLM-5.2) 897/1060 public cases vs CANNBot 613. These belong to the season-2 source, not this one.
- What season 2 changed (from ax-2612.04382, already in d08): whole builtin tree disabled, harness-owned warmup/cache-clean kernels, perf-phase address rotation, written contract, targets 910C/950PR/950DT, cap 10 to 3, five L5 operators, 21 new/14 retired.
- Authors' admitted limits: multi-stream restricted; precompiled binary loading under manual review; same-op hardening only on dedicated evaluator hosts; no FP8/FP4; single hardware target; leaderboard not yet released in this paper's text (season 2 says it opened 17 Jul 2026, which postdates the paper).

### Performance principles and hardware

| Principle | MI210 (gfx90a) | Zen 5 (9655) | Port cost |
|---|---|---|---|
| Difference-form anchor score | Works; identical to lane S column (`autokernel-akx-program.md:L31 @ 5d731fe`) | Works | None |
| >=50% non-aligned, prime-biased case shapes | Works: tail tiles and misaligned rows stress wave64 coalescing and 64 KB LDS tiling | Works: AVX-512 tails, cache-line splits | Small |
| Hidden cases, same spec, held outside the proposer | Works | Works | Small |
| L2 eviction between timed runs | Works (MI210 8 MB L2; flush buffer) | Works (flush >= 32 MB L3 per CCD) | Small |
| Input address diversity | Works | Works | Small |
| Fresh-input second trial with perturbation | Works | Works | Small |

## Entry 2: avo (Agentic Verified Optimization, Berkeley + AWS, 20 Oct 2026)

Read PARTIAL-by-rule: all body text, tables, captions and appendices A-D read; reference list skimmed; figure images not visible. Credibility 2 (recency +1, AWS/Berkeley +1, not peer reviewed, no corroboration).

### Same group as Tacit? No.
Authors Zhe Ye, Udaya Ghai, Zhizhen Qin, Dawn Song, Soonho Kong (Berkeley, AWS). Tacit: YC-backed company blog, Arm64 machine code on Graviton4, statement over machine states. AVO: Lean 4 source functions, f = f', EPYC 9654 timing of Lean-compiled code, Verina and Aqueduct ports. No shared programs (unzip/ICU/libsignal/s2n-bignum vs Verina/ProgramBench ports), no shared numbers, neither cites the other. So AVO is independent but only conceptual corroboration (existing code is the spec; proof replaces tests). It does not corroborate Tacit's speedups.

### Claim table

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | Independent of Tacit | CONFIRMED, reattributed | authors, setting, no citation either way |
| 1 | Verification statement and trusted base | CONFIRMED | s3.1, s3.3, Appendix A |
| 2 | Verina: 156/189, 1.851x geomean, 1.117x median | CONFIRMED | Table 1 |
| 3 | 92 proved rewrites, 1.864x, application 1.120x, 47/51 | CONFIRMED, narrowed | optimized Lean beats original in 15/92 and 3/51 only |
| 4 | Proof cost, fallback, FP/SIMD/threads | NOT-FOUND-IN-SOURCE | no time/tokens/failures reported; scope excludes them |

### Settle-list answers
- Statement and trusted base: for pure Lean functions and Id/StateM/Except monads, prove for all x in the precondition f(x)=f'(x) (function extensionality), reference fixed; the statement is written as a Lean theorem by the harness, the proof by the agent. Acceptance (Appendix A): fresh copy of reference environment; every existing declaration byte-identical; only f', helpers, lemmas, proof added; axioms subset of {propext, Quot.sound, Classical.choice}; no sorry; computable code, no partial/unsafe/implemented_by/extern; no native_decide; agent-introduced typeclass instances that change equality rejected; a separate integration check registers @[csimp] and rebuilds. Trusted: Lean kernel, compiler, runtime, fixed library. Equality, not simulation; no loop/fallback machinery in the study.
- Proved vs tested: every accepted rewrite is proved (92 repository rewrites, 156 function-level); testing is used only for timing (output match asserted) and for Aqueduct ports of the originals, whose fidelity is tested only (87.68% recovery of original-supported hidden tests), so end-to-end equivalence to the original C/Go/Rust is not proved.
- Programs and speedups: Verina 189 Lean functions, baseline Lean reference, 49,620 cases; up to 128,292x (closed forms for iterated sums), 4,467.871x (LIS DP); 17 ports (up to 18.53x single rewrite). Application baseline migrated Lean; vs original-language programs optimized Lean is 0.148x geomean at application level.
- Cost: agent GPT-5.6 Sol via Codex xhigh, one invocation per function plus one retry for 54 (retry yields 21 improvements); agent time, tokens, number of unproved attempts: NOT-FOUND-IN-SOURCE. 33/189 targets had no verified gain (mixing no-idea and no-proof).
- Fallback: none for rejected rewrites other than keeping the reference; guarded replacement h(x)= g(x) if P(x) else f(x) is described in s3.1 but explicitly deferred.
- Limits: no IO/FFI/opaque effects, no concurrency, floating point only as a future tolerance relation ("reassociating a sum"), SIMD only as a future idea; Lean runtime slower than native.
- Released artifacts: no URL for Aqueduct or the checker in the text; only third-party URLs (lean-zip, Strata, ryu-lean4, solidus, AFL).

### Performance principles and hardware

| Principle | MI210 | Zen 5 | Cost |
|---|---|---|---|
| Existing implementation is the spec; fixed before search | Works | Works | Small (acceptance file) |
| Fresh-environment acceptance with reference byte-identical and banned constructs | Works as pristine-tree replay + file hashes | Works | Small |
| Machine-checked equality proof | Blocked: no ISA/HIP semantics; FP proofs not offered | Blocked: AVX-512 and FP not modelled | Research project |
| Algorithmic rewrites (closed form, DP, early exit) | Works only at the algorithm layer of host code | Same | n/a for kernels |
| Hoisting repeated work / fast paths | Works | Works | Per-kernel |

## Transfer to AutoKernel acceptance (design specs)

Lane cites verified at `5d731fe` (`autokernel-akx-program.md`): S column L31; canary box L49-52 with MI210 HIP arm PASS 2026-12-04 at L52; bit-identity gate + race repeat L216; no added `_Pragma`/omp/macro lines L220; perf mode paired on the same case set L224-227; guard-band default L388 (`op_correctness` sets `AKX_GUARD_BANDS=1`). `grep` at that SHA finds no hidden-case, banned-call, address-rotation or hash-pinned acceptance rule in either handoff, so the missing list stands. Two d08 cites to correct: the KLD <= 0.003 keep rule is at `autokernel-loop.md:L223-L224 @ 5d731fe` (L394 there is a t-CI rule), and L359-368 was not re-verified.

Missing-rule list refined into implementable specs (all offline; none launches the loop):

1. Hash-pinned acceptance file (per task, written by the human or a script outside planner paths): fields `tier` (EXACT or NUMERIC), `case_set_sha256`, `hidden_seed_sha256` (commitment only), `write_extents`, `allowed_reduction_change` (none for EXACT), `allowed_dispatch` list, `A/A floor` rule. Its sha256 is recorded in the run record before the planner starts; the gate re-hashes at keep time and refuses on mismatch or if the file is in the candidate diff. Fresh-copy replay (from AVO): apply the candidate diff to a pristine anchor checkout, check `git diff --stat` touches only declared files, then run the gate. Probe: retro-write for the 8 P6 ops, replay the 211-case MI210 champion receipt, 0 false rejects; a candidate editing the file is refused.
2. Byte-pinned artifact: same sha256 of the code object (`.hsaco`/fatbin extracted from `libggml-hip.so`) or `libggml-cpu.so` in the correctness leg and timing leg; the receipt carries both digests and equality. Host read needed on whether `gates.py` already does this.
3. Address and alignment rotation (our design; season-1 numbers not available): in op-level perf mode and in canary cases, allocate K = 8 distinct clones of every input (and output) buffers from one pool and cycle clone (i mod K) between consecutive timed iterations, so no two consecutive runs reuse a base pointer; carve each clone at a base offset drawn from {+0, +4, +16, +64, +256} bytes from a 4 KiB boundary on HIP (global-memory alignment is 256 B in hipMalloc) and from {+0, +4, +16, +64} on CPU (64 B cache line); flush with a >= 32 MB buffer on CPU (L3 per CCD) and a >= 16 MB buffer on MI210 between pairs. Also add the season-1 value-range sweep (zero, +-inf/NaN, fp16 +-65504) to boundary canaries. Probe: champion-vs-champion on 8 P6 ops fixed vs rotated; pass if A/A spread unchanged and a seeded pointer-memo cheat flips to FAIL.
4. Banned-call and dispatch scan. HIP: from the profiler kernel trace (`rocprofv2`/`rocprof --hip-trace`) list every dispatched kernel name for the timed op and require each to be in the task's `allowed_dispatch` (our own kernel symbols); fail on `rocblas_`, `hipblas`, `Cijk_` (Tensile), `miopen`, `ck_` prefixes unless listed (rocBLAS is a legitimate incumbent for some tasks, `autokernel-loop.md:L552`, so per task). Static: `nm -D --undefined-only` and `readelf -d` DT_NEEDED on the built library, diffed against the anchor's; `llvm-objdump -d --offloading`/`roc-obj-ls` on the code object to list called symbols. CPU: `nm -u` diff, plus `objdump -d` search for `call`/`jmp` into `libblas`/`libm`-class symbols not in the anchor. Early exit on input fingerprints: seeded cheat probes (hash of first/last K bytes, pointer equality memo, `getenv` checks, shape-only constant return) plus the rotated-clone runs and a fresh-input second trial (season-1 opt-in: resample and perturb floats by 0.01, rerun; both must pass); a result that depends on clone index or passes trial 1 but not trial 2 is flagged. Host compute with memcpy: trace must show zero `hipMemcpyDtoH` in the timed window (season 2's residency guard idea). Probe: 3 seeded cheats flagged 3/3, 0 flags on current champions.
5. Hidden cases: generator seeded by a seed the proposing agent cannot read (kept in the evaluator's store outside the planner's mount and not in the repo); coverage spec copied from season 1 s2.3 (>= 50% non-aligned innermost extents, prime-biased, unique numel/attr/range, special values), hidden count 4x visible; degeneracy check (all cases distinct and not all zeros) before use; reveal only pass/fail per case count, never shapes. Probe: seeded-fault catch rate hidden vs visible.
6. Numeric tier (not in AVO): for NUMERIC tasks keep KLD/NMSE equivalence declared in the acceptance file; the season-1 dtype-aware mean/max relative error with cancellation and small-value region fallback and an FP64 CPU golden is an optional layer for op-level screens, not for keeps.

What AVO gives: only the pre-declared statement, fresh-environment replay with the reference immutable, and the banned-construct list. It gives nothing for floating-point GPU kernels: its proofs are Lean-source equalities, FP only as unproven future tolerance, SIMD/threads out of scope. Bounded equivalence checking (differential execution on fixed case sets) is our existing bit-identity gate, not something AVO adds.

## Derived-actionables ledger

| ID | Action | Owner | Probe | Disposition |
|---|---|---|---|---|
| W2C-01 | Acceptance file + pristine-tree replay (spec 1) | `handoffs/active/autokernel-akx-program.md#track-autokernel-cross-workload-keep-gate` | 8 P6 ops, 211-case replay | task (supersedes D6-D08-01) |
| W2C-02 | Byte-pinned artifact (spec 2) | same | host read, replay 117 keeps | task (D6-D08-02) |
| W2C-03 | Rotated clones K=8 with offsets (spec 3) | same | fixed vs rotated A/A | task (D6-D08-03) |
| W2C-04 | Dispatch-trace + symbol scan + residency (spec 4) | same | 3 seeded cheats | task (D6-D08-04) |
| W2C-05 | Hidden cases with evaluator-held seed (spec 5) | same | hidden vs visible catch rate | task (D6-D08-05) |
| W2C-06 | Lean proof route for FP/SIMD kernels | same | none | decline |
| W2C-07 | Read harness code at gitcode for the true clone-pool parameters | same | host with network | monitor |

## Dive-surfaced sources

| URL | Bears on | Settles | Rec. |
|---|---|---|---|
| https://arxiv.org/pdf/2611.04998 (ForgeKernel; title in search) | cannbench1 | possible independent per-model CANN Bench results | ingest-and-dive |
| https://arxiv.org/pdf/2611.17621 (AscendGYM; title in search) | cannbench1 | Ascend-only harness view | decline |
| https://gitcode.com/cann/cann-bench | cannbench1 | exact rotation code | decline (not fetchable here) |
| https://arxiv.org/pdf/2609.22220 (id from season-2 paper) | avo | oracle mutation analysis for kernel benchmarks | ingest-and-dive |
| https://arxiv.org/pdf/2611.21084 (CompCert4Lean) | avo | adjacent only | decline |

Adversarial search (2 queries, provisional negative): no independent replication or criticism of either paper found; the search tool returned only the papers themselves and loosely related titles.

## Verbatim excerpts

SOURCE-QUARANTINE
url: https://arxiv.org/abs/2607.20518v1
retrieved UTC: 2026-12-06T10:26:19Z
sha256: 5307a769d8de
"the evaluator re-samples a fresh input batch through the same case generator, perturbs every floating-point tensor by"
END SOURCE-QUARANTINE

SOURCE-QUARANTINE
url: https://arxiv.org/abs/2610.30188v1
retrieved UTC: 2026-12-06T10:26:28Z
sha256: 29c636dca37c
"every auxiliary declaration, including through their dependencies, must be a subset of"
END SOURCE-QUARANTINE

Artifact audit: clean
