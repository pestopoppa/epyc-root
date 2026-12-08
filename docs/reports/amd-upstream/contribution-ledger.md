# AMD upstream coordinator ledger (INF-88 / AMD-UP-0)

**Dated:** 2026-12-08. Read-only audit: nothing built, benchmarked, committed or posted. This file grants no publication, DCO or outreach authority.
**Owner handoff:** [`amd-upstream-contribution.md`](../../../handoffs/active/amd-upstream-contribution.md). Detail stays in [`cpu-candidates.md`](cpu-candidates.md), [`gpu-candidates.md`](gpu-candidates.md) and [`article-claim-ledger.md`](article-claim-ledger.md); this ledger records disposition and corrections to them.

Abbreviations: `EIR` = `/mnt/raid0/llm/epyc-inference-research` (paths read at `origin/main`); `UP4` = `EIR:data/amd-up4-20261204/`; `LL` = `/mnt/raid0/llm/llama.cpp`.

## 1. Pinned source and environment baseline

### Refs

| Repo | `origin` main/master (matched live `ls-remote`) | Local checkout HEAD |
|---|---|---|
| epyc-root (`/workspace`) | `c85a52d23495dd4d94f27e7a33755000b14af175` | `279a55baf60d32ecf049327c3681cfe1f2a26ec7` (differs) |
| epyc-orchestrator | `43bc5905a4a5c4d5e0f8468f5fcce413729d5a6a` | `ab2f9aa3d4b846f13a7042b91bd273bdfcd53091` (differs) |
| epyc-inference-research | `4e4643196f9d70b26b857ee82d81a6fc1c1a5cfb` | `ed80dce67b0150398c57f5c81a7c5af69cb8f932` (differs) |
| llama.cpp upstream (`ggml-org`) | `0a59041a37667478c8dd35f5b37ed264455372ef` | n/a |

The local EIR checkout does not contain `data/amd-up4-20261204/`; read it with `git show origin/main:<path>`.

| llama.cpp fork ref | SHA | Role |
|---|---|---|
| `production-consolidated-v11` (local, fork remote, both production store symlinks) | `32a68f07a` | production |
| `champion/llama-cpp` (fork remote) | `0a183dfce` | standing champion, not production (INF-65 status line) |
| `experimental/v12-unified-20261204` | `96dc34adc` | older v12 ref quoted by INF-88 section 1 |
| CPU / GPU discovery tips | `d8e3ccea4` / `48b191b4c` | AMD-UP-1 / AMD-UP-2 ranges |

Both scout reports compared against upstream `7a7142b20`; AMD-UP-4 against `a274a3948`. Upstream has moved since.

### Toolchain and hardware (read from the agent container, 2026-12-08)

- ROCm: `hipconfig` 6.2.41133 (the 6.2.4 of the receipts); `/opt/rocm/.info/version` 6.2.0-66.
- **Constraint:** upstream `ggml/src/ggml-hip/CMakeLists.txt` at `0a59041a3` fails configure below ROCm/HIP **6.3**. No clean upstream HIP build is possible on this stack. INF-88 A1 forbids upgrading the production host ROCm; an isolated >=6.3 environment or maintainer CI is needed (neither verified available).
- CPU: AMD EPYC 9655, 4 NUMA nodes, 1133 GiB visible.
- GPU: one Instinct MI210 (gfx90a) listed by `rocm-smi`. INF-88 records a second card on hand, not installed.
- Not attested here: clocks, BIOS, memory speed, PCIe topology.

## 2. Unified upstream candidate register

Seq = position in the operator-agreed order: **1** llama.cpp PR, **2** AITER issue, **3** `ai_dev_program` brief, **4** hardware ask, **5** article. `—` = no position assigned.

| ID | Mechanism | Seq | Status | Provenance / licence | Evidence | Open gates before submission |
|---|---|---|---|---|---|---|
| G1 | Q8_0 `SET_ROWS` 32-lane kernel, `set-rows.cu` hunk of `97873eae1` | **1** (operator-selected) | `selected`, not draft-ready | PASS, MIT-compatible, own code: `UP4 amd_up4_provenance_audit.json` | see 2.1 | see 2.1 |
| C1 | AVX-512 `quantize_row_q8_K` (`56fe8ef0a` + `quants.c` hunk of `93f975c87`) | 1, second PR "weeks later" | `needs-evidence` | Attribution review **open** (carrier commits touch IQK files) | 12.27→1.96 us in `56fe8ef0a` message only, pre-E22; no receipt | Attribution; re-implement without the GCC fp-contract attribute; bit-exact test; fresh microbench and pp512 A/B |
| G2 | Multi-workgroup `ARGMAX` (`d3c836d57` + `932491382`) | — | `needs-evidence` | Own code (AMD-UP-2) | 101.9→12.8 us in INF-65 prose; no raw receipt | **Rebase onto upstream `666841044` (#33974, changes `argmax.cu` for all `-inf` rows)**; new large-row tests; CUDA untested |
| G3 | M=1 wave64 GEMV, `mmvf.cu` part of `a8ca0cc48` | — | `needs-evidence` | Own code | 17.82→14.40 ms in commit message only | Check overlap with upstream PR #33953 (BF16 mmvf, opened per INF-88 K4); hand re-port; paired A/B |
| C2 | Radix `ARGSORT` for router rows, slice of `9cb1c3d61` | — | `needs-evidence` | Own code | Bundle receipt only (INF-65) | Isolated microbench; tie-order check |
| C3 | Parallel radix `TOP_K`, `7a9293152` | — | `needs-evidence` | Own code | `EIR:data/c26-campaign-20261130/S2-WAVE8-Q38FN-48T-NODES23.json`, +9.51%, n=2/arm; its parity hashes are of empty input | Clean A/B with real parity; review size |
| C4 | AVX-512 `tanh`, slice of `87abdb232` | — | `discover` (reserve) | Own code | none | Any isolated evidence |
| X1 | CDNA2 DPP prefix sum: **MI210 confirmation of upstream's merged #32867**, not our contribution | — | comment draft saved | Upstream's mechanism | `EIR:data/gpu-mi210/hip_dpp_prefix_sum_gfx90a_inf88_confirmation_20261207.md` + `wave34_1_dpp_cumsum_and_kld_gate_20261207.json` (`58af7ec12`): 43/43 shapes faster, median 1.22x, 15/15 tests | Operator approval to post; ROCm 6.2.4 / fork build disclosed |
| B1 | K-shift correctness fixes H2/H3 (llama.cpp bug report; H1 fixed locally) | — | draft for operator review | Operator must rewrite in own words (draft's note) | [`kshift-h1-h3-upstream-draft-20261208.md`](../kshift-h1-h3-upstream-draft-20261208.md); fork `f810599a6`; `EIR@9556d2532` `data/wave37-20261208/KSHIFT-H1-H3-MODEL-VERIFY-W37.json` | Reproduce on clean upstream HEAD (not recorded); operator approval |
| A1 | AITER issue: MI210 measurements and gfx942/950 mapping question | **2** | `discover`; **no draft, no selected operator** | Not reviewed. `3d9acf320` embeds AITER `.co` binaries: not a contribution | INF-06 row `ak-asm-aiter-vs-c12-timing-20261117-r2`: topksoftmax 8.39x, i8gemm 1.49x (AITER ahead of C12). Indicative only (kernel vs graph time, not quiet); **raw file is scratch-only** under `/mnt/raid0/llm/tmp/` | INF-88 A1 support census, A2 semantic mapping; durable re-measure; G1 public first |
| L1 | CK / hipBLASLt / ROCm Systems / Triton / vLLM / ZenDNN | — | not scouted (AMD-UP-3 open) | — | — | Only when a selected candidate's root cause points there |

Note on A1: those timings show AITER faster than our champion on two families, so they do not by themselves support "an improvement we offer AITER". The issue's content still has to be chosen.

Already public, for context: [llama.cpp issue #31654](https://github.com/ggml-org/llama.cpp/issues/31654), operator-approved, filed 2026-11-04 (`kv-cache-program.md`). Its current state was not checked.

### 2.1 G1 detail

**Receipts**

| File under `UP4` | Blob | Added by |
|---|---|---|
| `amd_up4_rocm624_abba_receipt.json` | `c76466bc791d` | `EIR@4c4245c55` |
| `amd_up4_provenance_audit.json` | `3ec37cf5a9d0` | `EIR@4c4245c55` |
| `mi210_w32_crossover_78shapes.txt` | `37ccf08e6920` | `EIR@59dfe3018` |
| `amd_up4_gated_upstream.diff` | `35fec40598e8` | `EIR@d147772cc` |
| `pr_summary.md` | `8dec0a1be84d` | `EIR@d147772cc` |

**Measured** (op level, median wall us per `graph_compute`; fork binary at `32a68f07a`; not an upstream build; no protocol id):

- 30-shape ABBA x4, n=8 per arm: destination bytes identical in 16/16 runs. All 24 shapes with `n_rows <= 64` faster (-4.3% to -17.3%). Some `n_rows=512` shapes slower, up to +50.4%.
- 78-shape crossover: 65/65 shapes at <=6144 blocks faster; 13/13 at >=8192 blocks slower (up to +117%). Nothing measured between.

**State correction:** INF-88 still lists the low-block-count gate as pending. A gated diff (`<= 6144` blocks) exists in `UP4`, and `git apply --check` passes against `set-rows.cu` at `0a59041a3`.

**Gaps found by this audit**

1. The `s1-amd-up4-upstream-20261204` worktree still holds the **ungated, env-switched** patch, uncommitted, on `a274a3948`. The gated version is not what that worktree contains. Neither `amd-up4` branch is on the fork remote.
2. The 78-shape file is a bare table: no binary SHA, rep count, arm design or output hashes. `pr_summary.md` calls it "bit-exact ABBA"; that is not shown by the file.
3. The gated diff has not been compiled or run as written on any recorded build. It uses `__shfl_xor` directly where upstream has `ggml_cuda_shfl_xor`.
4. The gated diff narrows the guard to `cc == GGML_CUDA_CC_CDNA2`; the audit describes `GGML_CUDA_CC_IS_CDNA2`.

**Open gates:** commit the gated patch; re-run the crossover with a full receipt; ROCm >=6.3 upstream build and `test-backend-ops -o SET_ROWS`; independent review (INF-88 G5); search open upstream PRs/issues (not done); `Assisted-by:` trailer and truthful AI disclosure; operator review of every line, DCO and submission approval. INF-88 asks for "merged or under public review" before step 2.

## 3. Handoff overlap and ownership

| Handoff (row) | Overlap | Owner of the work | INF-88 does |
|---|---|---|---|
| `amd-upstream-contribution.md` (INF-88) | this program | INF-88 | candidate disposition, drafts |
| `kernel-champion-and-promotion.md` (INF-65) | source lineages, C2/G2 receipts, X1 box (closed), rebase-after-v12 | INF-65 | cites only |
| `autokernel-loop.md` (INF-06) | AITER gfx90a timing and port boxes; `AK-ASM-T1-SPILL` evidence | INF-06; autonomous search stays held (`op-ak-hold`) | reuses for A1; opens no search |
| `cpu-decode-roofline-program.md` (INF-70) | C3 evidence; RT-6/RT-7/RT-10 residency | INF-70 | cites only. **RT-7 is `[x]`**, while INF-88 section 7 calls it the hybrid track's "first live piece" |
| `speculative-decoding.md` (INF-50) | H2 verification work, DFlash2 | INF-50 | AMD-UP-6 liaises; no new rows |
| `kv-cache-program.md` (RTG-58) | issue #31654; KV layout work | RTG-58 | no duplicate report |
| `long-context-program.md` | B1 K-shift (`KSHIFT-FIX-MODEL-TEST`, open for champion fold) | long-context program | tracks submission gate only |
| `colab-training-program.md` (INF-89) | none found by keyword search | INF-89 | nothing; off-host NVIDIA training is not CUDA test coverage for patches unless the operator says so |
| `quantization-and-low-bit.md` (INF-80) | no upstream-submission overlap found by keyword search | INF-80 | IQK/EXL3 work stays there |

`inference-research-index.md:19` still gives INF-88's next action as "AMD-UP-0 ... AMD-UP-1, AMD-UP-2, AMD-UP-4"; AMD-UP-1/2 are `[x]`. Index not edited.

## 4. Stale README and status claims (not modified)

Line numbers are at the `origin/main` SHAs in section 1.

| File:line | Claim | Verified state 2026-12-08 |
|---|---|---|
| root `README.md:35` | "AMD AI Lab website" | **Public-name violation:** INF-88 section 1 says the public name is PestoPoppa Inference Lab and "AMD AI Lab" is internal only. Fix before any outreach |
| root `README.md:36`, `:38` | production is v10 `ffc1bac82` | v11 `32a68f07a`; both store symlinks point to v11 builds |
| root `README.md:44-59` (recent history) | newest entry is the 2026-09-22 v10 freeze | v11 promoted 2026-12-03 |
| root `README.md:15` | 29 wiki articles (2026-07-29 compile) | 32 `wiki/*.md` files now (includes index files; dated count, drift only) |
| root `README.md:18` | 936 intake entries | about 3,983 `id:` entries by line grep |
| root `README.md:182` | ~460 GB/s aggregate | INF-88 section 1: not the current measured ceiling (E22 era reset). Label as nominal or cite the measured figure |
| research `README.md:5` | ~460 GB/s aggregate | same |
| research `README.md:237` | production is v10 `ffc1bac82`, build 10303 | v11 `32a68f07a`, build 10944 |
| orchestrator `README.md:3` | "CPU-only", 20 llama-server ports | MI210 serving roles appear at lines 67-68 of the same file; port count predates retirements |
| orchestrator `README.md:5` | "No GPU." | one MI210 installed |
| orchestrator `README.md:54-69` | "Historical Production Snapshot (2026-05-24)", v5 | table mixes in 2026-09-27 rows (lines 66-68); not a coherent snapshot |
| orchestrator `README.md:158-162` | gemma-4-26B worker x3 instances | `wiki/inference-serving.md` (SSU-F8) says `:8072/:8082/:8182` have not existed since 2026-09-22 |
| orchestrator `README.md:180` | 30+ suites, 57 K questions | research `README.md:50`: 79,479 questions, 38 suites |

Not stale: "ROCm 6.2" (root `:184`, research `:149`). Not verified: live ports and lineup (no servers queried), routing-classifier "shadow mode" (`:41`), AutoPilot "continuously-running" (`:3`).

Also open from the article ledger: no unmodified-upstream MI210 baseline exists, and no GPU headline receipt carries a protocol id. No "faster than upstream" statement may appear in the brief, ask or article.

## 5. Next actions

### Unblocked (local preparation, no publication)

| # | Action | Needs |
|---|---|---|
| 1 | Put the gated G1 diff on a committed branch with its test | S1 / worktree owner |
| 2 | Re-run the G1 crossover with a full receipt on the fork binary | MI210 grant through the normal queue |
| 3 | Search open upstream PRs/issues for G1, G2, G3, C1, B1 | network |
| 4 | C1 attribution review and clean re-implementation | none |
| 5 | A1 support census and semantic mapping; choose the issue's operator | read-only AITER clone |
| 6 | AMD-UP-3 scout, only where a selected candidate points | none |
| 7 | README fixes from section 4 | owning sessions |

### Hardware / environment gated

- Clean upstream HIP build and test of G1: isolated ROCm >=6.3.
- Any CUDA behaviour claim (G2): NVIDIA hardware or maintainer run.
- gfx942 / gfx950 behaviour, AITER A3-A6: cloud, loan or maintainer CI.

### Operator gated (none granted by this ledger)

- Opening any public PR (G1, then C1; no batches).
- DCO / sign-off and AI-usage disclosure; only a human certifies.
- Posting any AITER issue (A1), upstream bug report (B1) or comment (X1).
- Any AMD contact: `ai_dev_program` brief (3), compute or hardware request (4).
- Article publication on `epyc-web` or ROCm Blogs (5).
- v12 promotion timing and the rebase that follows it.

**AMD-UP-0 status:** this ledger covers refs, overlap, the register and the README audit. Work allocation over the session bus was not done, and the README items are reported, not fixed. The checkbox is left to its owner.
