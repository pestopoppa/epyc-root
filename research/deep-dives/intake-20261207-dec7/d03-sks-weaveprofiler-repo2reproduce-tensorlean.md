# D03: SKS, WeaveProfiler, Repo2Reproduce, TensorLean 66 vs 72

Lane head `5f735f71884b8264fe1e19ae07d430ff69336808`. Anchors and per-claim data: `wave1/d03.json`. SKS, WeaveProfiler and Repo2Reproduce read in full; TensorLean re-read only where needed for reconciliation and claim checks.

## Bottom line
- **66 vs 72 is not a conflict.** README: "finding 66 correctness bugs (in 888 instances), plus 6 additional bugs in Triton, TileLang, and TileOPs." and "we share all 72 correctness bugs". Paper: "uncovers 66 previously unknown correctness bugs across 888 instances in the three libraries". Rows: FA-2 19, FA-3 14, FA-4 10, DeepGEMM 8, Liger 15 (=66) + Triton 1, TileLang 2, TileOPs 3 (=6). Repo `2f70cfc`.
- Neither WeaveProfiler nor Repo2Reproduce ran on gfx90a.
- SKS's gain is small and unablated; census our own history before changing the AK loop.

## SKS (intake-3631)
| # | Verdict | Note |
|---|---|---|
| 0 | CONFIRMED | KernelFoundry L2-58 trajectory: 1.748 -> composite 1.778 ms, tile-only 1.168 ms. A motivating example, not SKS output. |
| 1 | CONFIRMED | Saves a generation call only; every tested Backup still costs a full validation slot. |
| 2 | CONFIRMED | Replay changes the top action in 52/1176 records (4.4%); the paper states it does not estimate end-to-end effect. |
| 3 | CONFIRMED | RTX 4090, gpt-6-luna high. Margin over Greedy is 2.196 vs 2.136 (about 2.8%); Greedy wins Level-2 geomean 3.113 vs 2.916. No variance or no-backup ablation reported. |
| 4 | CONFIRMED | 11/133 = 8.3% of tested backups improve the incumbent. |

Verified anchors: 5.

**Principles.** Test the full composite first; keep at most one core subset rebuilt on the same parent; admit it only if Main fails or gains under 1%; make it compete for a later slot; give no backup credit with one slot left.

**AutoKernel slot budgeting (MI210 and EPYC).** The policy ports; the economics may not. A Backup saves an LLM call but spends a measured slot, and AK's measured slots are the costly part (my judgment). The 1% admission threshold must be replaced by each row's noise floor. The generator's core/extra tags are unchecked beyond source replay, and only 56.4% of tested backups were correct.

## WeaveProfiler (intake-3632)
| # | Verdict | Note |
|---|---|---|
| 0 | CONFIRMED | The 36/36 arm loops until the harness checks pass, and "valid" is defined by those checks; denominators differ (72 vs 36). |
| 1 | CONFIRMED | H20 3- and 5-stage Triton GEMMs. |
| 2 | CONFIRMED | One register holds the write cursor only. Total added registers are +2 (CUDA GEMM) and +8 (Triton GEMM). Median is over kernels that passed a <=10% overhead gate. |
| 3 | CONFIRMED | The authors directed the agent after reading the timeline; speedup measured uninstrumented. Not an autonomous result. |

Verified anchors: 5.

**Principles.** The LLM only names stages; a deterministic harness injects and checks (instructions preserved, no new spills or occupancy drop, bitwise output, complete events, <=10% overhead). Per-wave buffer slices without atomics; one shared clock read per stage boundary; time async loads from issue to the completing wait. Case results: fuse GEMM1+GEMM2 and overlap communication with compute (H20); the MI308X guided agent reached 1,043 us vs 1,245 us unguided (one run each).

**gfx90a check.** The operator's "s_memtime/s_memrealtime stamp in one SGPR/VGPR, no LDS" is NOT-FOUND-IN-SOURCE. The paper's one register is a 32-bit cursor (16-bit slice, 15-bit position, overflow flag); records go to a global buffer. The following is my background knowledge, **not verified here**:
- The analogues would be s_memtime (shader cycles) per boundary and s_memrealtime at entry and exit.
- A clock read needs a transient 64-bit SGPR pair, and HIP C++ does not guarantee the cursor stays in an SGPR.
- No LDS is needed, so the 64 KB limit is untouched; check VGPR occupancy steps in the code-object metadata.
- rocprofv3 thread trace may already give an intra-kernel view on gfx90a. Check it before building anything (D03-A1).

Wave64, no FP8: the NVIDIA async primitives and FP8 case study do not carry over. Code is "open-sourced soon". **EPYC:** the per-thread-buffer, shared-boundary-stamp idea applies with rdtsc (my inference).

## Repo2Reproduce (intake-3633)
| # | Verdict | Note |
|---|---|---|
| 0 | CONFIRMED | Also the CoMRes premature-exit case. |
| 1 | CONFIRMED | Bidirectional reconciliation skill, Sec 4.2. |
| 2 | CONFIRMED | Self-benchmark, one baseline, no repeats or ablation. Paper is internally inconsistent: 25 vs "22-task"/"22 papers"; tolerance 0.05 (Sec 5) vs "2%" (Sec 8). |
| 3 | CONFIRMED | SageAttention port at about 43% of local FA2 TOPS before GEAK. "436.0 TOPS, 1.13x FA2" does not match 436.0/325.6 = 1.34x. |
| 4 | CONFIRMED | Verbatim rule in App A.2. |

Verified anchors: 5.

**GPUs.** MI355X for the benchmark (Sec 6); MI325X for NSNQuant and APB; SageAttention's "same AMD GPU" is unnamed. No gfx90a.

**Principles.** Controller owns stage state; settings are reconciled paper-to-code and code-to-paper; repairs are bounded (two); numeric parity and performance are accepted separately; the timed path must reach the ported kernel. Port ladder: existing ROCm, portable path, HIPIFY plus repairs (including shared-memory limits and 32-lane assumptions, both relevant to wave64), targeted Triton rewrite. **amd-upstream:** context only; I derive no new box.

## TensorLean (intake-3453)
| # | Verdict | Note |
|---|---|---|
| 0 | CONFIRMED | Table 4 per-library 19+14+10+8+15 = 66; README rows match exactly. |
| 1 | CONFIRMED | Eight classes, first seven observed. |
| 2 | CONFIRMED | Previously uncertain. Tags on the 66 in-scope README rows (repo 2f70cfc) reproduce 42/22/13/10/8/8/4 exactly. |
| 3 | CONFIRMED | Verbatim. |
| 4 | CONFIRMED | Verbatim, Sec 6.2. |
| 5 | CONFIRMED | Type 4 = 18/66, 1-45 instances. |
| 6 | CONFIRMED | Verbatim; DeepGEMM M=4096 example present. |
| 7 | CONFIRMED | Four Liger kernels, 282 autotuned instances. |
| 8 | CONFIRMED | Checked by targeted read of the push/pull passage. |
| 9 | CONFIRMED | 89/91; <=17 default, <=52 with triggering inputs. |
| 10 | CONFIRMED | Median 40 s, max 78 min, 0.1:1-0.5:1, spec_layout 51-76%. |

Verified anchors: 5.

**LDS/barrier happens-before check.** The method (release pushes writes, acquire pulls them; race and termination checks) is sound in principle for s_barrier/LDS, but the implementation is PTX-only, needs Uniform control flow and hand-written layouts. It cannot gate HIP candidates today, and I recommend against a gfx90a port. Keep the empirical canaries: `AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1` is already ticked with these trigger shapes; `AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1` still awaits its CPU arm. 9 of 66 bugs were latent, so repeat-run determinism cannot show race freedom.

**EPYC.** Tail handling, int32 offset overflow (about 25 of the 66 rows by keyword count), unwritten outputs and -inf rows apply to AVX-512 kernels.

**Index error found.** The intake-3518 note cites TileOPs #1584/#1727 as an LDS missing-barrier class. Per README, #1584 is a wrong-stride shared-memory race and #1727 is a global-memory race from a missing barrier.

## Derived-actionables ledger
| ID | Owner | Tag | Action | Done when |
|---|---|---|---|---|
| D03-A1 | handoffs/active/autokernel-akx-program.md (kernel-performance-runbook Stage 3) | inference | MI210 intra-kernel timeline: try rocprofv3 thread trace on one MMQ or FA kernel first; prototype s_memtime stage stamps only if it is unusable | Receipt states whether thread trace yields a per-wave stage timeline on gfx90a; if not, a two-stage stamp prototype reports bitwise output, VGPR/SGPR/LDS/spill deltas and uninstrumented-vs-instrumented time (<=10%). |
| D03-A2 | handoffs/active/autokernel-loop.md | non-inference | Offline census of rejected or failed multi-edit AK proposals: how many have a separable core, and what the extra measurement slots would cost | Counts filed with journal digest; backup retention is trialled only if separable cores are common enough to plausibly beat the next fresh proposal. |
| D03-A3 | research/intake_index.yaml (integrator) | non-inference | Mark intake-3453 claim 2 confirmed; correct the intake-3518 note calling TileOPs #1584/#1727 an LDS missing-barrier class | Index updated: #1584 is a wrong-stride shared-memory write-write race; #1727 is a global-memory race from a missing barrier. |
| D03-A4 | AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (existing box, S2) | non-inference | State in the gate report that a repeat-determinism PASS is not race-freedom | Report text carries the limitation; no new box. |

Not proposed: a Lean/PTX port; adopting Repo2Reproduce; any change to the live AK selection rule. No handoff was edited.

## Dive-surfaced sources (not in dedup_index; not read)
- https://github.com/wyffffff/speculative-kernel-search (SKS code, via intake-3631)
- https://github.com/AMD-AGI/Repo2Reproduce (Repo2Reproduce code, via intake-3633)
- https://arxiv.org/abs/2608.02611 (KernelBrain, budget-aware kernel search, via intake-3631)
- https://arxiv.org/abs/2606.17518 (SpecGen, speculative kernel generation, via intake-3631)
- https://arxiv.org/abs/2609.30059 (KernelOPT, dispatch-aware kernel search, via intake-3631)
- https://github.com/yao-jz/intra-kernel-profiler (IKP baseline profiler (CUDA), via intake-3632)

## Audit
Artifact audit: clean. All anchors verified against retained raw artifacts; no anchor_mark written; sources treated as data. README quotes come from the local clone and carry no claim_anchor (no retained artifact).
