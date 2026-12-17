# AMD AI Lab — upstream contribution, publication and hardware collaboration program

**Row**: INF-88
**Domain**: inference-research

**Prepared:** 2026-12-04 | **Revised:** 2026-12-04 after operator audit (sequencing, llama.cpp upstream rules, AITER issue-first, hybrid split, public-web state) | **Status:** proposed execution handoff; operator-directed intake and preparation, not authorization to publish or alter production | **Domain:** inference research / external collaboration | **Suggested owner:** inference-research coordinator with CPU, HIP, reproducibility and publication subagents | **Suggested destination:** an existing appropriate track in `epyc-root/handoffs/active/`, or a new handoff only if the current index has no owner. Indexed as INF-88 in `inference-research-index.md`.

**Scratch**: `/mnt/raid0/llm/tmp/amd-upstream-contribution/` · worktrees: `/mnt/raid0/llm/worktrees/amd-upstream-contribution-*`

## 0. Mission and execution contract

Extract the most valuable *already demonstrated* improvements from the EPYC local-inference project, determine whether they solve problems in upstream open-source AMD inference stacks, and prepare narrowly scoped, reproducible contributions. Establish a repeatable pathway from internal kernel research to upstream PRs, external technical articles, and AMD engineering collaboration. Use newer hardware access to validate portability and investigate genuinely new architecture opportunities, especially PCIe-attached CDNA4 in a heterogeneous EPYC system.

**Do not turn this into a new broad optimization campaign.** The first deliverables are an evidence-backed contribution inventory, one submission-ready patch, one article outline with a claim ledger, and a hardware evaluation proposal. The existing project already has a large research and evidence corpus. Mine it first. Do not start a parallel research registry, autonomous search loop, benchmark harness or governance system. Reuse existing structures, fold into existing work, and do not duplicate closed experiments. Prepare external drafts locally; the operator approves public submissions, DCO attestations, hardware commitments and communication with AMD. No agent may impersonate the operator or sign a legal certification without authorization.

### Sequencing (operator-agreed 2026-12-04)

The objective is to show AMD what has been achieved on the MI210 and earn access to newer Instinct hardware. Order of external steps:

1. One small llama.cpp PR, merged or under public review.
2. One AITER issue with MI210 measurements (an issue, not a patch: see section 4).
3. The `ai_dev_program` brief, linking both.
4. The hardware ask.
5. The article, published first in a blog section of `epyc-web`, then offered to ROCm Blogs.

The hybrid track (section 7) is split into its own row and runs in parallel; it is not deferred and not part of the first packet.

### Immediate dispatch (parallel read-only preparation)

**First wave is AMD-UP-0, AMD-UP-1, AMD-UP-2 and AMD-UP-4 only** (coordinator plus three scouts, inside the 3-5 width ceiling). AMD-UP-3 and AMD-UP-5 start after a first candidate is selected. AMD-UP-6 is the separate hybrid row.

- [x] **AMD-UP-CPU-BASE-1** [inference] Run paired `P-UPSTREAM-CPU-1` unmodified-upstream CPU baseline (`origin/master@0a59041a3`, build `13112` pre-built with `ZERO_GPU_LINKS_OK` at `/mnt/raid0/llm/llama-worktrees/upstream-cpu-0a59041a3-20261208/build-cpu/bin/llama-bench`) vs frozen `v11` (`32a68f07a`) and standing unified champion (`406a6fffe` or Wave 39 `3318353b4`) on clean Zen 5 Nodes 2+3 48T (`--physcpubind=48-95 --interleave=2,3`) using turnkey runner `/mnt/raid0/llm/tmp/upstream-cpu-baseline-20261208/run_upstream_cpu_baseline.py` (S2 immediate coordination: `/mnt/raid0/llm/tmp/upstream-cpu-baseline-20261208/COORDINATION_S2.md`; operator directive 2026-12-08).
      · done when: fail-closed `preflight_membw.sh` passes and `P-UPSTREAM-CPU-1-RECEIPT-20261208.json` reports 3-rep interleaved `ABC/CBA/ABC` ratios with 95% CIs across `Q38FN-UD-IQ4_XS`, `Q36-35B-A3B-Q8`, and `Qwen4-35B-A3B-Q8` archived to `epyc-inference-research`
      · gate: none        · inputs: `docs/reviews/2026-12-08-strategic-sparring-fable52.md`
  - ✅ 2026-12-08 DONE (S2 Zen 5 Nodes 2+3 48T `--physcpubind=48-95 --interleave=2,3 -t 48 -fa 1 -ctk q8_0 -ctv q8_0 -r 3`, 3-rep interleaved `ABC/CBA/ABC`, Wave 39 champion `3318353b4` vs frozen `v11` `32a68f07a` vs unmodified `upstream@0a59041a3`; Nodes 2+3 STREAM preflight PASS post-`POSIX_FADV_DONTNEED` `1,753 GiB` reclaim: Node 2 `112.2/115.5 GB/s`, Node 3 `113.6/117.0 GB/s`, 48T half `247.0 GB/s` read-dot; `epyc-inference-research@8a760c730`, [`P-UPSTREAM-CPU-1-RECEIPT-20261208.json`](../../repos/epyc-inference-research/data/wave39-20261208/P-UPSTREAM-CPU-1-RECEIPT-20261208.json)): **`Qwen3.8-Flash-Next-UD-IQ4_XS`:** `pp512` `181.3 -> 550.8 t/s` (**`3.038x`**, `CI [3.001,3.074]`; `v11 0.972x`, `champ/v11 3.125x`), `pp2048` `184.2 -> 541.7` (**`2.942x`**, `CI [2.791,3.093]`), `tg64_d0` `20.41 -> 26.44` (**`1.295x`**, `CI [1.121,1.469]`; `v11 1.205x`), `tg32_d8192` `18.95 -> 26.68` (**`1.408x`**, `CI [1.357,1.458]`; `v11 1.295x`), `tg32_d32768` `18.18 -> 25.99` (**`1.430x`**, `CI [1.391,1.468]`; `v11 1.318x`). **`Qwen3.6-35B-A3B-MTP-Q8_0`:** `pp512` `475.0 -> 1,300.4 t/s` (**`2.737x`**, `CI [2.554,2.921]`; `v11 1.210x`, `champ/v11 2.264x`), `tg64_d0` `40.07 -> 51.48` (**`1.285x`**, `CI [1.279,1.291]`; `v11 1.240x`), `tg32_d8192` `31.72 -> 48.66` (**`1.534x`**, `CI [1.504,1.564]`; `v11 1.497x`). **`Qwen4-35B-A3B-Q8_0`** (`v11` unsupported): `pp512` `301.0 -> 949.5 t/s` (**`3.431x`** overall / `2.676x` vs reps 2–3), `tg64_d0` `27.64 -> 41.02` (**`1.484x`**, `CI [1.407,1.562]`), `tg32_d8192` `28.70 -> 39.62` (**`1.381x`**, `CI [1.293,1.468]`). `[belief: cc]`
- [x] **AMD-UP-GPU-BASE-1** [inference] Paired unmodified-upstream MI210 GPU baseline. ✅ 2026-12-09 PASS (S1 MI210 GPU[0] Node 0 0-15, zero env overrides, P-GPU-1 rocm-smi attested before/after; `EIR@651d3eb9d`; probe dir `/mnt/raid0/llm/tmp/gpu2-rocm63-window-20261208/probe/`):
  - **G5 PASS:** clean unmodified `origin/master@0a59041a3` HIP build (llama-bench + llama-server, `[352/352]`) inside `rocm/dev-ubuntu-24.04:6.4.1` (HIP 6.4.43483 / AMD clang 19 / gfx90a; `ggml-hip/CMakeLists.txt:55` VERSION_LESS 6.3 passed cleanly; host ROCm 6.2.0 untouched).
  - **G6 PASS:** zero-GPU static VGPR/spill audit (`EIR@651d3eb9d` `data/wave40-20261209/G6_ROCM641_STATIC_VGPR_AUDIT_20261209.json`) across G5 `0a59041a3` (0 spills across Q8_0/Q4_K/IQ4_XS/IQ3_XXS/IQ2_XXS MMVQ) and exact same-source `fdfabc802` `mmvq.cu` 2x2 checklist matrix ({default LTO, `-fno-offload-lto`} x {default, unroll=600}) vs host 6.2.0: 448 matched MMVQ kernels, 0 VGPR spill regressions, 0 scratch regressions, 29 improvements vs 11 minor 1-tier occupancy drops (net +18); device offload-LTO OFF by default.
  - **P-UPSTREAM-GPU-1 PASS (22/22 cells:** 15 3-rep interleaved `ABC/CBA/ABC` llama-bench + 7 served np=1/4/8 llama-server; Arm A upstream `0a59041a3` ROCm 6.4.1 vs Arm B v11 `32a68f07a` ROCm 6.2.0 vs Arm C Wave 40 Final Champion `fdfabc802` ROCm 6.2.0; `EIR@651d3eb9d` `data/wave40-20261209/P-UPSTREAM-GPU-1-RECEIPT-20261209.json`):
    - `Qwen4-35B-A3B-Q8_0` (v11 unsupported): pp512 `874.0 -> 3270.1` (**3.748x**, CI `[3.21,4.29]`), tg64_d0 `67.9 -> 126.0` (**1.892x**), tg32_d32768 `30.35 -> 78.64` (**2.610x**, CI `[1.23,3.99]`); served d1k (bit-exact): np=1 `63.1 -> 142.0` (**2.253x**), np=4 `114.9 -> 327.7` (**2.851x**), np=8 `173.9 -> 406.7` (**2.339x**).
    - `Qwen4-35B-A3B-Q4_K_M` (v11 unsupported): pp512 `2591.4 -> 2605.3` (**1.005x**), tg64_d0 `70.7 -> 124.5` (**1.760x**, CI `[1.72,1.80]`), tg32_d32768 `54.8 -> 83.2` (**1.524x**); served d1k (bit-exact): np=1 `67.6 -> 129.0` (**1.908x**), np=4 `114.0 -> 364.4` (**3.196x**), np=8 `176.2 -> 443.9` (**2.519x**).
    - `Qwen3.6-35B-A3B-MTP-Q8_0`: pp512 `2803.8 -> 3949.4` (**1.409x**; v11 0.855x), tg64_d0 `102.0 -> 139.5` (**1.376x**; v11 1.340x), tg32_d32768 `43.5 -> 117.0` (**2.623x**; v11 3.047x); served np=4 d1k (bit-exact) `187.0 -> 383.9` (**2.052x**; v11 1.537x).
    - `Qwen3.8-27B-Q8_0`: pp512 `902.8 -> 1285.3` (**1.429x**), pp2048 `940.1 -> 1323.2` (**1.408x**, CI `[1.37,1.44]`), tg64_d0 `29.8 -> 38.6` (**1.293x**), tg32_d32768 `21.6 -> 24.4` (**1.128x**). Actionable upstream delta at d>=64k T=1: tg32_d65536 `15.19` vs `13.70` (**0.904x**), tg32_d131072 `15.31` vs `12.81` (**0.837x**, CI `[0.830,0.843]`); gv7 vs upstream fattn follow-up flagged for post-upgrade rebase.
- [ ] **AMD-UP-0 — coordinator:** establish current source refs, check existing handoff overlap, allocate work through the existing session bus/rowflow, create one shared contribution ledger. Reconcile stale README and hardware status. Own integration, not every implementation.
  - 2026-12-08 (S3 Wave 21D partial — box stays `[ ]` OPEN pending bus allocation & live upstream PR/issue search): created unified coordinator ledger [`docs/reports/amd-upstream/contribution-ledger.md`](../../docs/reports/amd-upstream/contribution-ledger.md) pinning all repo refs, unifying CPU/GPU/AITER/library candidates + S1 `AMD-UP-4` receipt, mapping handoff overlaps, and auditing stale README/hardware claims (flagged barred name at `README.md:35` — **removed in Wave 25E along with v11 `32a68f07a` update; `epyc-orchestrator/README.md` (`e78c69b9`) and `epyc-inference-research/README.md` (`2c5d14b2f`) hardware/v11 claims also reconciled in Wave 26**; upstream `argmax.cu` #33974 rebase need, ROCm >=6.3 upstream build gate remain). [no-belief: offline-audit]
- [x] **AMD-UP-1 — CPU / llama.cpp:** inventory separable CPU contributions from C27-r7 and earlier accepted changes; produce top three candidates with exact commit/lineage, upstream equivalence search and evidence. ✅ 2026-12-04 DONE: `docs/reports/amd-upstream/cpu-candidates.md` (top three: AVX-512 `quantize_row_q8_K`, radix ARGSORT for MoE router rows, parallel radix CPU `TOP_K`; 19 of 41 commits IQK-vetoed; read-only, nothing built or measured).
- [x] **AMD-UP-2 — HIP / llama.cpp / AITER:** inventory accepted MI210 improvements from C27-r20 and earlier accepted changes; map to AITER or native ggml interfaces. Check actual gfx90a support at operator level, not just repository marketing. Identify top three. ✅ 2026-12-04 DONE: `docs/reports/amd-upstream/gpu-candidates.md` (top three: Q8_0 `SET_ROWS` sub-warp kernel, multi-block `ARGMAX`, M=1 wave64 GEMV; about 20 of 29 commits live in fork-only files; read-only, nothing built or measured; AITER mapping not done).
- [ ] **AMD-UP-3 — library / runtime / compiler scout:** inspect current CK, hipBLASLt, ROCm Systems, Triton, vLLM and ZenDNN ownership; check duplicate issues/PRs; determine whether a root-cause library fix is justified. No speculative multi-repo ports.
  - 2026-12-08 (S3 Wave 22A partial — box stays `[ ]` OPEN pending live GitHub duplicate-issue searches): created [`docs/reports/amd-upstream/library-runtime-scout.md`](../../docs/reports/amd-upstream/library-runtime-scout.md) mapping ownership across CK/hipBLASLt/ROCm Systems/Triton/vLLM/AITER/ZenDNN/`llama.cpp`; all 6 current candidates route **NO** for library/runtime ports (stay in `llama.cpp`; no selected AITER operator yet); flagged container ROCm `6.2.0-66` (HIP `6.2.41133`) vs quoted `6.2.4` for pre-publication reconciliation. [no-belief: offline-audit]
- [ ] **AMD-UP-4 — measurement and license reviewer:** review candidate provenance and measurement sufficiency, architecture dispatch, third-party lineage and applicable licenses; independent correctness and benchmark review of the selected patch.
  - 2026-12-04 (S1 MI210 Pure-GPU, wrap-up #5; box stays `[ ]`):
    - Provenance/license audit of 97873eae1 (`ggml/src/ggml-cuda/set-rows.cu`, +117 lines): MIT-clean, fork-owner authored, no third-party/AITER/Apache code; guarded by `#if defined(GGML_USE_HIP)` + `GGML_CUDA_CC_IS_CDNA2(cc)`.
    - Upstream rebase: clean onto origin/master@a274a3948 (branch `s1-amd-up4-upstream-20261204`, adds `std::is_same_v<src_t, float>` guard for upstream #32387 BF16 SET_ROWS). Clean upstream host build blocked: origin/master `ggml/src/ggml-hip/CMakeLists.txt:55` requires ROCm/HIP >= 6.3; host has ROCm 6.2.4.
    - ROCm 6.2.4 single-binary ABBA on MI210 gfx90a (branch `s1-amd-up4-rocm624-abba` off 32a68f07a; `GGML_HIP_SET_ROWS_Q8_0_W32=0/1`; 4x ABBA over 30 KV shapes, d_head={128,256} x n_kv_head={2,4,8} x n_rows={1,4,16,64,512}):
      - bit_exact=true on all 16 ABBA runs (SHA-256 f083ab555a0f...); `test-backend-ops test -o SET_ROWS` PASS both arms.
      - n_rows <= 64: -4.3% to -17.3% faster on 24/24 shapes (peak -17.29%, d_head=256, n_kv_head=8, n_rows=4).
      - Prefill regression at n_rows=512: +3.84% to +50.40% slower (d_head=256, n_kv_head=8: 25.91 -> 38.97 us) once n_blocks saturates MI210 CUs.
    - Gate before any upstream PR: restrict W32 to low-block-count / decode shapes (e.g. n_rows <= 64 / low n_blocks).
    - Still open pending: low-block-count dispatch gate, ROCm >= 6.3 clean upstream build, operator DCO/submission approval.
    - Evidence: epyc-inference-research@4c4245c55 (`data/amd-up4-20261204/amd_up4_rocm624_abba_receipt.json`, `amd_up4_provenance_audit.json`).
- [ ] **AMD-UP-5 — publications / collaboration:** prepare evidence-linked articles, a short technical brief and a scoped MI350P evaluation request; check current ROCm Blogs submission destination and program routes.
  - 2026-12-08 (S3 Wave 22B partial — box stays `[ ]` OPEN pending Step 1–2 links, ROCm Blogs YAML verification, and operator approval): created local-draft-only package [`docs/reports/amd-upstream/publication-and-mi350p-brief.md`](../../docs/reports/amd-upstream/publication-and-mi350p-brief.md) (article outline bound to `article-claim-ledger.md`, ~270-word `ai_dev_program` brief with `[PENDING LINK]` placeholders, and bottom-up TBD-from-pilot MI350P request; zero barred public name, zero fabricated hours/prices, zero external publication). [no-belief: offline-audit]
- [x] **AMD-UP-6 — hybrid/speculation liaison:** reconcile existing hybrid inference and speculative-decoding handoffs, distinguish demonstrated results from hypotheses, and assemble a bounded cross-generation experiment plan. Do not reopen retired work or introduce unapproved serving changes. ✅ 2026-12-08 DONE (S3 Wave 21E): [`docs/reports/amd-upstream/hybrid-speculation-plan.md`](../../docs/reports/amd-upstream/hybrid-speculation-plan.md) reconciles `INF-50`/`INF-70`/`INF-77`/`INF-45`/`INF-89`/`RTG-58` into demonstrated receipts vs unmeasured hypotheses vs retired/do-not-reopen paths + bounded H1/H2/H3 cross-generation plan (flagged DS41 12-08 repeat `4bd8c2287` inconclusive & expert-cache `1.38x` vs fastest static arm; zero serving changes). [no-belief: offline-audit]

**Article evidence (2026-12-04):** claim ledger at `docs/reports/amd-upstream/article-claim-ledger.md`. No measurement of unmodified upstream llama.cpp on the MI210 exists (resolved 2026-12-09: P-UPSTREAM-GPU-1, `EIR@651d3eb9d`), no GPU receipt carries a protocol id, and several bandwidth figures on the public site lack receipts or exceed the measured 1,433 GB/s HBM ceiling; see its sections B, C and E before drafting.

**First PR selected (operator 2026-12-04):** the Q8_0 `SET_ROWS` 32-lane kernel (hunk of `97873eae1`, `set-rows.cu`, HIP and CDNA2 guarded). Next: clean upstream worktree, bit-exactness test, paired microbenchmark with a receipt on an MI210 slot from the GPU session. Second PR, weeks later and after attribution review: AVX-512 `quantize_row_q8_K`.

**Site bandwidth figures corrected 2026-12-04** (`epyc-web` catalog): measured 1,433 GB/s ceiling stated, 27B end-to-end recomputed from v11 gate rates, Q8/Q4 attention shown as physical. Ledger correction: the 1,330.2 GB/s SwiGLU figure does have a source, feature `Q8-BW-ROOFLINE-M1-8-V2` (`e46ef8f8a`) in `C27-r5.serving-config.json`; no raw timing receipt was located.

First checkpoint: all scouts return structured evidence rows, not free-form wish lists. Coordinator selects one fast upstream win and one strategically important portable candidate. If the latter is blocked on hardware, keep work on the first independent. Use worktrees and existing resource locks; no concurrent jobs on overlapping measurement footprints. Keep context and scheduling within current project rules. Finish with the native wrap-up, progress log and index updates.

## 1. Ground truth and mandatory preflight

### Current repository evidence (reviewed 2026-12-04)

| Item | Source / known state |
|---|---|
| Umbrella | [epyc-root](https://github.com/pestopoppa/epyc-root), governance and knowledge base |
| Active research | [epyc-inference-research](https://github.com/pestopoppa/epyc-inference-research), experiments, evaluation, benchmark evidence, raw HIP authoring and kernel research |
| Production engine | [llama.cpp v11](https://github.com/pestopoppa/llama.cpp/tree/production-consolidated-v11), `32a68f07aa52a7ece99bcccd365119071bb7feea`, build `10944`, promoted 2026-12-03 per INF-83 |
| CPU lineage | C27-r7-cpu-final `d8e3ccea4`, build `10914`; 41 pure-CPU commits atop C27-r6 `339922d77` |
| GPU lineage | C27-r20-GPU `48b191b4c`, build `10902`; 29 commits per INF-65 |
| Experimental | v12 unified `96dc34adc` as of Dec 4, CPU gates passed, MI210 gate pending per INF-65; **not production** |
| Orchestrator | [epyc-orchestrator](https://github.com/pestopoppa/epyc-orchestrator), local multi-model serving, routing, optimization and eval integration |
| Legacy | [amd-epyc-inference](https://github.com/pestopoppa/amd-epyc-inference) archived; historical provenance only |
| Public web | `epyc-web` is public since 2026-12-04 and served at https://epyc.pestopoppa.com/ (GitHub Pages; the earlier `amd-lab` subdomain is retired). Public name is **PestoPoppa Inference Lab** with a non-affiliation and trademark notice (`epyc-web@84373ba`, operator 2026-12-04); "AMD AI Lab" is an internal program label only and must not appear as a name in any public brief, article, PR or site (history scanned clean before the flip). MIT LICENSE and footer contact links (email, X, `epyc-root`) landed in `epyc-web@bc43580`, closing `WEB-1`. The custom domain stays with `WEB-2` in `engineering-hygiene-backlog.md`; do not duplicate it here. |
| Fork divergence | v11 forks from upstream at `a8dc0e326` (2026-07-16): 899 commits ahead, 2,939 behind, about 231k inserted lines (measured 2026-12-04 against `origin/master` `017c3a785`) |

**Hardware:** EPYC 9655 (Zen 5, 96C/192T), 12-channel DDR5-5600, documented 1.13 TB, NPS4; MI210 gfx90a/CDNA2, 64 GB HBM2e per card. One MI210 is installed (`rocm-smi`, 2026-12-04). A second card is on hand but not installed; plan no multi-GPU test and make no two-card claim until it is installed and attested. Confirm topology, ROCm version, clocks, BIOS and NUMA placement from current host attestation before making a claim or planning multi-GPU tests. Do not treat purchase plans as deployed capacity.

**Important era fence:** INF-83 and INF-70 record a November 29 DDR5/interleave restoration; pre-restoration CPU bandwidth/NUMA results are not directly comparable to the current era. Use current memory preflight and current protocol/era rules. Earlier ~460 GB/s README figures are not the current measured ceiling. No BIOS tuning or production changes in this handoff. The current v11 binary, launch recipe and model artifact are separate evidence axes; a commit by itself does not define performance.

**Important governance fence:** the operator's 2026-12-03 decision is recorded in INF-65 (`kernel-champion-and-promotion.md`, note on the `AKAGG-ADOPT-SNAPSHOT` box): "continuous autonomous MI210 AutoKernel search loops retired at v11 roofline floor; standalone C6/hardening gate library retained". The standing `op-ak-hold` in `holds.yaml` covers the autonomous loop generally. Retained standalone hardening/correctness work may proceed only within its existing authorization. Upstream extraction is not permission to revive the autonomous search loop, promote v12, edit frozen v11 or reopen retired boxes.

### Read before work

Use current versions of `AGENTS.md`, `CLAUDE.md`, `MEASUREMENT.md` and its annexes, `agents/shared/MEASUREMENT_POLICY.md`, `agents/shared/OPERATING_CONSTRAINTS.md`, the master and inference-research handoff indices, repo-specific instructions and current session/resource coordination contracts. Use `kb-search` where appropriate. Source discovery starts here:

- [INF-65 kernel champion and promotion](https://github.com/pestopoppa/epyc-root/blob/main/handoffs/active/kernel-champion-and-promotion.md) — accepted lineages and receipts.
- [INF-83 v11 promotion checklist](https://github.com/pestopoppa/epyc-root/blob/main/handoffs/active/v11-promotion-checklist.md) — ratification, era fence and manifests.
- [INF-70 CPU decode roofline](https://github.com/pestopoppa/epyc-root/blob/main/handoffs/active/cpu-decode-roofline-program.md) — CPU deltas, caveats, superseded evidence.
- [INF-06 AutoKernel](https://github.com/pestopoppa/epyc-root/blob/main/handoffs/active/autokernel-loop.md) and its archived/closed ledgers; INF-82 AKX program; INF-50 speculative decoding; INF-80 quantization/low-bit tracks. Follow live index moves, do not resurrect obsolete file paths.
- `docs/reference/kernel-manifests/serving-configs/` and `artifacts/operator/v11-ratification-package-20261203-32a68f07a.json`; `artifacts/operator/production-baseline.32a68f07a.json`.
- [Measurement constitution](https://github.com/pestopoppa/epyc-root/blob/main/MEASUREMENT.md) and [agent digest](https://github.com/pestopoppa/epyc-root/blob/main/agents/shared/MEASUREMENT_POLICY.md).
- [Research README](https://github.com/pestopoppa/epyc-inference-research/blob/main/README.md), `docs/reference/benchmarks/RESULTS.md`, `docs/data/`, `docs/design/`, and `scripts/kernel_rnd/autokernel/controller/ARENA_INTEGRATION.md`.
- `wiki/INDEX.md`, `wiki/inference-serving.md`, relevant wiki and intake entries, completed GPU kernel-authoring/verification tracks. Search current hybrid handoffs rather than guessing filenames. Use original receipt and raw data, not a copied headline.

Check live upstream refs at execution time. Commands for read-only extraction (adapt to actual remotes and local checkout; no force pushes):

```bash
git remote -v
git rev-parse --verify 32a68f07aa52a7ece99bcccd365119071bb7feea
git log --reverse --format='%h %s' 339922d77..d8e3ccea4
git diff --stat 339922d77..d8e3ccea4
git show --stat 48b191b4c
git show --no-patch --format='%P' 32a68f07aa52a7ece99bcccd365119071bb7feea
```

Find actual GPU fork point via DAG, manifests and parent records before taking a range. A range is a discovery set, not a patch. Review upstream history, `git merge-base`, `git log --cherry-pick`, blame, patch-id and open/merged PRs. Verify third-party sources and prior upstream lineage before claiming novelty. Never push the private production stack or wholesale fork delta.

## 2. Research portfolio and proposed contribution order

| Research axis | Candidate families (not assertions of portable wins) | Primary outlet |
|---|---|---|
| EPYC CPU | AVX-512/VNNI quantized dot products, IQK integration, NUMA-aware dispatch, row tiling, attention/prefill, synchronization, memory traffic | llama.cpp first; ZenDNN only for matching primitives |
| CDNA2 GPU | MMVQ/MMQ, quantized GEMV/GEMM, fused dequantization, vectorized loads, MFMA, attention, scheduling, launch overhead and HBM utilization | llama.cpp and AITER; CK or hipBLASLt for matching library-level defects |
| Speculation | native MTP/DFlash/DSpark; verification cost curve, adaptive depth, confidence-aware scheduling; acceptance and verification work | llama.cpp and vLLM; AITER for operator bottlenecks |
| Hybrid | CPU/GPU expert partitioning, static hot residency, cold CPU execution, predictive prefetch and transfer overlap | llama.cpp / serving engine, ROCm runtime only where root cause proved |
| Research tooling | microbenchmarks, counters, workload census, reproducible correctness/validation, architecture support tests | upstream-native tests; ROCm Blogs for broader method |

**P0**: smallest accepted change with isolated gain or correctness benefit, easy review, compatible semantics and upstream fit. Select one CPU or GPU patch in llama.cpp (already the native implementation) and/or one AITER operator candidate. Do not insist on AITER if the best first patch belongs elsewhere. **P1**: one AITER-native operator improvement with CDNA2 and newer-architecture relevance. **P2**: shared library or compiler improvements only after a minimal reproduction isolates their boundary. **P3**: larger speculative/hybrid integration and publication work, coordinated with maintainers.

Examples to investigate from the v11 CPU manifest: sparse prefill flash-attention tiling, QSA mask-elision, Q6K row-1 MTP path, GDN row tiling, DeepSeek LID/VNNI and TOPK routing. These are discovery leads; model-specific code or changes already merged upstream may not be contributions. GPU leads include historical MMQ/MMVQ paths, Q8 weight-vector decode, Q4_K fixes, fused attention and quantized prefill. Confirm that each is actually present/accepted in the chosen lineage; do not promote historical near-keeps or experimental candidates into accepted wins. Verify external suitability independently of internal production success.

## 3. Upstream target map and routing decisions

| Repository | Scope / candidates | Decision test | Priority |
|---|---|---|---|
| [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) | ggml CPU/AVX-512 and HIP quantized kernels, model execution, speculative decoding | Does the native GGUF/ggml representation or serving API matter? If yes, start here. | P0 |
| [ROCm/aiter](https://github.com/ROCm/aiter) | HIP, CK, Triton/Gluon and other backends; fused inference ops, MoE, quantization, attention | Can the algorithm map to an existing AITER operator and supported tensor format, with measurable gain on its actual workloads? | P0–P1 |
| [ROCm/composable_kernel](https://github.com/ROCm/composable_kernel) | tiled GEMM/attention, templates, layouts, instances | Does the improvement belong in a reusable CK primitive? Check current implementation home and repo status. | P1–P2 |
| [ROCm/hipBLASLt](https://github.com/ROCm/hipBLASLt) | GEMM algorithms, dispatch and tuning | Is the bottleneck in hipBLASLt with an equivalent supported layout/type? Check current source home before PR. | P2 |
| [ROCm/rocm-systems](https://github.com/ROCm/rocm-systems) | HIP/runtime, memory allocation, transfers, profiling, peer/topology behavior | Can a minimal runtime-level reproduction demonstrate a defect or improvement beyond llama.cpp? | P2 |
| [triton-lang/triton](https://github.com/triton-lang/triton) | AMD backend lowering, code generation, layouts, compiler | Is the inefficiency caused by compiler lowering rather than a kernel authoring choice? Attach minimized IR and ISA. | P2 |
| [vllm-project/vllm](https://github.com/vllm-project/vllm) | serving, batching, speculation, expert/weight placement | Is the mechanism portable to vLLM execution and scheduler semantics? Use AITER where it is already the integration point. | P2–P3 |
| [amd/ZenDNN](https://github.com/amd/ZenDNN) | EPYC CPU primitives | Is there a supported low-precision primitive with equivalent layout, numerics and actual consumer? | P2 |

These are candidate routes, not verified claims that every repo currently accepts patches or supports every device/dtype. Agent scout must resolve active canonical repo, contribution guide, license, maintainer policy, CI and supported versions (including monorepo migrations). Consult AMD's current ROCm project layout. No fork/port just for visibility. For each optimization select a primary owning layer; downstream integration may be separate and depend on the upstream fix. If a valid contribution already exists, record a link and close that candidate rather than duplicating it.

### llama.cpp upstream rules (P0 path; re-read `AGENTS.md` and `CONTRIBUTING.md` at upstream HEAD)

- **AI policy (as of `017c3a785`).** AI-generated code is allowed and the submitter is 100% responsible for every line. Commits use `Assisted-by: <assistant>`, never `Co-authored-by:` (the fork carries about 400 `Co-Authored-By: Claude` trailers, so every upstream commit is rewritten). Fill the PR template's AI usage disclosure truthfully; public text ends with an agent-naming footer. No batches of PRs in a short time, drafts included. Fully autonomous agents must not contribute: the operator reviews each change, owns its design and can defend it without the agent. This applies to kernels the AutoKernel search produced.
- **HIP shares the CUDA source.** Upstream has no separate AMD GPU backend; a HIP build compiles `ggml/src/ggml-cuda/`. Every GPU patch is either guarded so it only compiles for HIP, or the PR states plainly that it is untested on CUDA and asks maintainers to run it. There is no NVIDIA hardware here.
- **IQK is third-party lineage** (ik_llama.cpp). Vetoed for novelty claims by default; anything touching it needs attribution review before it enters the ledger as a candidate.
- **Rebase (operator decision 2026-12-04: rebase after v12).** The whole-project rebase onto current upstream is the first act of the cycle after v12 promotes, never on frozen v11 and never inside v12. Order: (1) both kernel sessions finish their current work and merge it into the v12 champion; (2) v12 is promoted; (3) the rebased tree is built on its own branch and validated as its own version, with no feature changes mixed in. Both sessions were told on 2026-12-04 not to rebase onto upstream themselves and that branches left outside the v12 champion need forward-porting afterwards. The first PR does not wait for it: re-implement the one selected candidate on a clean upstream worktree. Use the rebase to mark which fork patches upstream has made obsolete.
- **The rebase must not disturb in-flight candidate work.** As of 2026-12-04 two Antigravity sessions are building heavily on v11 `32a68f07a`: the GPU session on `experimental/s1-postv11-gpu-20261203` and its `s1-*` branches, and the CPU v12 session on the `cpu-v12-*` branches (latest logged head `cpu-v12-opt13-mqa512-q8-k2tile-20261204@f6df25dbb`). Do the rebase on its own branch and worktree. Never rebase, force-push or retarget their branches. Their work joins the rebased base only by forward-port (one feature per commit, test travelling with it) at a boundary each session chooses, after its pending gates and running chains have finished. Coordinate the cut point with both sessions over the session bus before starting.

### Candidate ledger (one row per independent mechanism)

Required fields: ID, rebase feasibility against current upstream master, source SHA/path/author, parent and dependencies, accepted/experimental/rejected status, source receipts and protocol/era, actual effect and confidence, workload and dtype/layout, theoretical mechanism, matching upstream operator/path/ref, existing issue/PR and owner, license/AI provenance, hardware requirements, architecture specificity, expected review size, portability risk, estimated effort, gate, rollback and status. Statuses: `discover`, `duplicate`, `not-applicable`, `needs-evidence`, `selected`, `draft-ready`, `operator-approved`, `submitted`, `merged`, `rejected`, `blocked-external`. Each terminal or blocked status needs evidence or named external dependency.

Rank by reviewability, measured value, direct fit, provenance, portability and time to proof (0–3 each, equal initial weights; score is a triage aid, not a performance claim). Hard veto: incompatible license, invalid measurements, unsafe correctness, unavailable essential device without a bounded verification route, or already upstream. Choose a first candidate that can finish with local resources. Leave hardware-dependent candidates in the separate validation queue.

## 4. AITER contribution playbook

Primary references verified through GitHub: [CONTRIBUTE.md](https://github.com/ROCm/aiter/blob/main/CONTRIBUTE.md), [CONTACTS.md](https://github.com/ROCm/aiter/blob/main/CONTACTS.md), [repository](https://github.com/ROCm/aiter). Re-read at current HEAD, including PR template, backend README, test and config conventions. Dec 4 guide explicitly invites new operators, optimized HIP/CK/Triton kernels and hardware support. Current guide names CI on MI300X (`gfx942`) and MI350X (`gfx950`); this updates older information about MI250X. It is not a guarantee of gfx90a CI, every operator's support, or MI350P-specific validation.

**First AITER deliverable is an issue, not a patch.** AITER builds and tests on gfx942/gfx950 and the MI210 is gfx90a, so a native patch most likely needs the hardware this program is trying to earn. File one evidence-backed issue (MI210 measurements, the mechanism, the question of how it maps to gfx942/gfx950) after the llama.cpp PR is public. A1 and A2 feed that issue; A3-A6 apply only once hardware or maintainer CI is available.

- [ ] **A1 — support census.** Pin source, ROCm, Python, torch and compiler versions; find device dispatch/guards, generated kernels, required instruction set and build/test coverage. Build a minimal upstream-native test for the selected operator in an isolated environment. The documented prebuild example targets gfx942/gfx950, so do not assume gfx90a builds or executes everything. Do not upgrade the production host ROCm stack. If gfx90a is unsupported, distinguish build issue, dispatch issue and genuinely incompatible instruction/dtype; ask maintainers before a broad legacy-support effort.
- [ ] **A2 — semantic translation.** Map ggml op, quant format (including block size, scales, packing, zero-points and accumulation), stride, shape distribution and tolerance to AITER. GGUF quantized layouts are not interchangeable with AITER tensor quantization or FP8/MXFP4. Reuse the optimization principle rather than blindly copy ggml code. Prove layout/numerical equivalence. If mismatch cannot be resolved economically, keep it in llama.cpp and choose a different AITER operator.
- [ ] **A3 — isolated patch.** Start from clean current upstream. Follow JIT/registration conventions, existing dependency and common code rules. Select one backend; avoid duplicate kernels. Architecture-specific fast path must be guarded by verified capability with correct fallback and regression tests. For Triton/Gluon use existing wrapper, repr, tuning JSON, tests and benchmark locations per current guide. No unrelated formatting or dependency additions. Large public API, multi-backend or new feature proposals should first be discussed in an issue.
- [ ] **A4 — native validation.** Include standalone tests in `op_tests/`, using existing correctness/reference and timing helpers (`checkAllclose`, `perftest`) where applicable. Profile with compatible ROCm tools; compare to the strongest relevant upstream baseline, not just PyTorch or a deliberately slow path. Run targeted CI recipe and regression coverage. Supply missing hardware matrix explicitly; request maintainer CI help if GPU fork jobs require approval.
- [ ] **A5 — prepare PR.** Follow one-backend-per-PR rule (separate/stack dependent changes when needed); use a current type prefix such as `[Perf]` or `[Kernel]`; component tags are automated per guide. Complete PR template, performance results, self-review and revision-specific question, address current automated findings and required checks. Follow current formatting/hooks (guide specifies Black, Ruff and clang-format-18 at review date). DCO sign-off (`git commit -s`) only by a human/authorized contributor able to certify origin and right to submit under project MIT terms. Check current policies on AI-assisted code. No auto-submission.
- [ ] **A6 — reviewer readiness.** The guide at review date requires self-review and baseline checks before human review; new pushes invalidate prior revision self-review. It specifies squash merge and approval including an AITER team reviewer; verify current rules. Contact the relevant area owner from `CONTACTS.md` (draft, subject to change), not a broadcast to every maintainer. If no response in about a week after readiness, use area contact/backup per guide. Keep public communication short, evidence-based and coordinated by operator.

Candidate first issue draft: "On [architecture], [operator, dtype, shape] is limited by [observed bottleneck]. We measured [baseline, method, result] and have a candidate [mechanism]. The change would preserve [semantics] and use [fallback]. Is this aligned with your preferred backend/architecture support? Can CI validate gfx942/gfx950?" Fill only verified facts; leave placeholders in local draft, never post them.

## 5. Standard contribution evidence package (applies to all repos)

Reuse the project's measurement constitution and upstream's native tests. Existing tooling takes precedence; do not create an alternate canonical bench. A minimal external reproduction script may wrap the upstream-native harness and document equivalence to the internal recipe. Benchmark and serving claims are different classes. Claims carry `(metric, protocol-id, n/reps, date, host-attestation ref)` plus artifact/recipe identities, scope, instrument class, category and uncertainty per current policy. If no sanctioned protocol covers a new external measurement, record it as observation and seek the prescribed protocol adoption path before using it as a decision gate. Upstream native measurement evidence can be supplied transparently without pretending it is already internally ratified.

| Artifact | Required content |
|---|---|
| Problem | Operator / bottleneck / affected workloads, why upstream needs it |
| Baseline | upstream SHA, dispatch path, software versions, exact model/quant artifact hash, launch recipe, clocks, topology; same conditions as candidate |
| Patch | minimal dependency-complete change, clear comments, feature/arch guards and fallback |
| Correctness | reference, predeclared tolerances, shape/dtype/stride/tail tests, seeds, determinism and parity where applicable; no hidden quality trade-off |
| Microbench | raw timings, repetitions/CI, effective and measured bandwidth where available, launch counts, throughput, paired speedup and regressions |
| End-to-end | prompt lengths, context depth, batch/slot counts, TTFT, decode and prefill t/s, p50/p95, aggregate wall throughput vs per-stream; production-optimal recipe as required |
| Profiling | counter/tool/version, VGPR/SGPR/LDS, wave occupancy, cache and HBM traffic, MFMA/vector utilization, launch gaps as relevant; CPU NUMA/DRAM/cache/IPC where applicable |
| Roofline | byte/FLOP model, theoretical ceiling and independently measured sustainable ceiling, assumptions and observed gaps |
| Portability | CDNA2, CDNA3, CDNA4 matrix, tests and status per architecture; CPU generation and ISA guards if applicable |
| Reproduction | scripts, env/build commands, SHA manifest, raw logs, repeatable inputs, license-safe synthetic/test data |
| Caveats | nulls, regressions, missing tests, statistical limits, hardware constraints, exclusions and license/IP provenance |

### Measurement design

- Fix model artifact, quantization, compiler flags (except tested delta), prompt/token stream, sampling seed, batch/context, KV type, speculative configuration and CPU/GPU affinity. Compare same exact upstream base with one change; compare production-optimal config separately. Run A/B or ABBA/randomized paired launches under existing protocol. Report independently timed launches as units, not correlated tokens or prompts as pseudoreplicates. Follow current rep floors (digest at review: ≥5 for ≥5% throughput claims, ≥10 for ≤2%; confirm live rules). Warm caches and JIT appropriately; report cold separately. Exclude no rows without recorded predeclared reason. Use no-concurrent-inference witness and resource claims; no unauthorized service interruptions/reboots.
- Distinguish model payload bytes, estimated logical tensor traffic and physical counter-measured DRAM/HBM bytes. A throughput estimate can exceed a nominal physical bandwidth due to reuse, cache or speculation; that is not proof of actual DRAM exceeding peak. Include weights, scales/metadata, activation reads/writes, KV/recurrent state, routing, partials and repeated traffic as applicable. Define useful operations and FLOP convention (FMA=2), compute precision and sustained roof. `BW_eff = defined useful bytes / elapsed`, `BW_phys = measured DRAM/HBM bytes / elapsed`, `AI = FLOPs / bytes` with matching byte denominator. `attainable_rate <= min(compute_ceiling, BW_ceiling * AI)` under the stated model; distinguish kernel roofline from full decode wall time. Use current preflight and counter docs, not outdated example peaks from other GPUs. If counters cannot be collected, say unavailable, label model estimates.
- Test tail shapes, nonaligned and noncontiguous layouts if supported, odd K, block boundaries, empty inputs if valid, NaN/Inf rules, accumulation precision and dispatch fallback. For exact paths test token parity/first divergence and long contexts. For approximate/finite-temperature speculation validate distribution/correct acceptance semantics, not just greedy parity or matching seeds. Include targeted quality checks under existing protocols; no claim of losslessness for approximations without proof.
- Report kernel-only timing separate from request wall time. Aggregate throughput = total generated tokens / common wall interval (including declared overhead), not sum of individual rates over different windows. Provide both aggregate and per-stream rates, plus latency; no cross-tokenizer speed comparisons as system utility. Use task_rate for cross-device/model comparisons per constitution. Distinguish accepted tokens, draft proposed, verified tokens and generated tokens; state amortization and effective traffic assumptions.
- Reuse canonical scripts (`bench_canonical.sh`, `canonical_recipe.py`) and applicable live P-BENCH-* / P-GPU-1 / P-DFLASH-LINEUP-1 / P-SHED-1 / parity and quality protocols. Confirm whether each protocol is ratified or staged. Use P-AK-SEARCH-1 for internal search verdicts only, not public decision claims. Existing stop-on-answer/futility rules, formal-gate interim rules, attestation and era policy are authoritative. Modified instruments require control or justified inability to manufacture the result. Do not cite scratch-only files as durable evidence.

### Gates and rollback

G0 source provenance and dedup pass; G1 baseline reproduction and dispatch witness; G2 predeclared numerical/correctness gate; G3 performance gain materially above uncertainty and practical threshold (set before run based on candidate and native protocol); G4 regression matrix + scope/fallback; G5 independent reviewer reproduces or checks raw evidence and upstream conventions; G6 operator approves external communication and DCO. No universal arbitrary percentage gate overrides native protocol. Correctness-only fixes need clear reproducer and no unjustified performance claims. Stop after bounded evidence demonstrates futility, duplicate work or incompatible semantics; document why and select next. Rollback is discard/revert isolated patch, never modify frozen production. Keep exact source and evidence receipts, including negative results. Hardware-dependent G4 rows remain unverified until run; request CI or restrict dispatch scope. Never describe a candidate as portable just because it compiles.

### Proposed portable package layout (adapt to existing artifact store, do not build a parallel registry)

```text
<CANDIDATE-ID>/
  summary.md             # problem, mechanism, evidence, scope, caveats
  provenance.json        # source and upstream SHAs, licenses, authorship, dependencies
  reproduce.md           # exact environment and commands
  patch.diff              # minimal upstream delta or branch ref
  tests/                  # or upstream-native test references
  raw/                    # durable logs / manifests, no secrets or unlicensed weights
  results.csv             # raw run records or immutable pointers
  analysis.md             # statistics, traffic model, profiler, regressions
  hardware-matrix.md      # measured vs not tested vs unsupported
  pr-draft.md              # upstream template, not posted
  review.md                # independent gate results
```

## 6. Cross-generation evaluation and AMD hardware request

**Strategic thesis:** MI210 is a practical development and affordability baseline, not the terminal architecture. MI350P is particularly interesting because it is a PCIe add-in card suitable in principle for the EPYC-centric system architecture, unlike assuming a cloud OAM platform reproduces local topology. AMD's [official MI350P product page](https://www.amd.com/en/products/accelerators/instinct/mi350/mi350p.html) lists 144 GB HBM3E, 4 TB/s peak memory bandwidth, PCIe 5.0 x16, passive double-slot form factor and 600 W maximum / 450 W configurable board power. These are manufacturer specs, not measured system performance. Confirm device target ID from runtime/docs; do not assume MI350X CI is MI350P board validation.

| Hardware | Role | Access / evidence status |
|---|---|---|
| EPYC 9655 + MI210 | local correctness, low-batch bandwidth, GGUF, PCIe and expert placement | existing platform; verify actual count, versions, topology |
| MI300X (CDNA3, gfx942) | AITER port, BF16/FP8 as supported, GEMM/attention/verification, compatibility | Developer Cloud publicly advertises MI300X; request credits, not presumed allocated |
| MI350X (CDNA4, gfx950) | CDNA4 instruction/dtype and kernel portability | AITER guide lists CI; request maintainer-run or separate allocation |
| MI350P (CDNA4 PCIe) | direct EPYC hybrid and 144 GB HBM residency experiments, PCIe bottlenecks | request physical evaluation/loan or equivalent accessible dedicated EPYC host; availability unconfirmed |
| Other supported current Instinct targets | opportunistic portability | only if useful and available; not mandatory for first PR |

AMD's [Developer Cloud](https://www.amd.com/en/developer/resources/cloud-access/amd-developer-cloud.html) advertises $100 initial credit for qualified developers, discretionary additional credits and contact `devcloudrequests@amd.com`. Its public page specifically describes MI300X, not guaranteed MI350P access. [Cloud evaluation programs](https://www.amd.com/en/developer/resources/cloud-access.html) differentiate open-source developer, enterprise/startup and academic/nonprofit tracks. Do not misrepresent eligibility. [Developer Program resources](https://developer.amd.com/resources/) invites project introductions to `ai_dev_program@amd.com` and describes member Discord and blogs. Request engineering contact, not merely hardware.

### Hardware evaluation proposal to prepare

- [ ] Establish first two evidence packages and portable scripts. Derive requested GPU-hours bottom-up: number of architectures × candidates × shape/config cells × reps × measured wall duration, plus build/profiling/retest budget. Quote an initial capped pilot, then expanded budget conditional on signal; no fabricated hours/pricing. Cloud single-device kernel jobs first; use bare-metal/dedicated topology for NUMA/PCIe when needed. Report actual accessible privileges/counters and CPU restrictions.
- [ ] Draft one-page proposal: existing v11 CPU/GPU lineages and reproducible results, open-source objectives, cross-gen matrix, AMD engineering alignment, explicit ask (MI300X/MI350-series cloud or CI; MI350P physical loan/evaluation/remote dedicated EPYC+MI350P; additional credits), schedule expressed as phases, output (PR(s), artifact(s), technical article) and constraints. No guaranteed speedups or delivery commitments until operator agrees.
- [ ] If physical hardware is offered, evaluate host compatibility separately: PCIe generation/lane allocation and NUMA root complex, BAR/IOMMU, PSU headroom/connectors, transient and thermals, passive directed airflow and chassis qualification, driver support. Do not assume a current MI210 cabinet is safe at 450–600 W. No procurement, loan contract, power/cooling change, or shipping details without operator approval. If local chassis is unsuitable, request qualified development chassis or remote bare-metal host.
- [ ] Stage scripts and inputs in isolated, license-compliant environments without credentials or proprietary data. Pin compiler/ROCm versions; compare common-denominator kernels before architecture-specific features. If versions differ, label confounding; separately profile native FP8/FP4 features only with valid matching semantics. Record board type, clock/power and telemetry. Do not extrapolate 4 TB/s peak into promised decode tokens/s.
- [ ] Return a hardware validation packet: actual measured architectures, operator tests, speedups/uncertainty, roofline, regressions, dispatch flags, missing rows, and PR update plan. If access denied, continue local contributions and maintainer CI; do not stop the program.

## 7. Separate track: hybrid EPYC–Instinct and hardware-aware speculation

**Runs now, as its own row, in parallel with the upstream packet** (operator 2026-12-04: split out, not deferred). `RT-7` under INF-70 (residency hit-rate curve for DS41 hot experts on the MI210) is its first live piece; fold into it and the existing speculative-decoding rows before adding new ones.

This is strategically differentiated but must not be confused with a completed deployment. Existing CPU-first and independent GPU serving lanes are not proof of cooperative per-token execution. Inspect existing hybrid and speculative handoffs, completed experiments, DFlash/DSpark receipts and current serving posture. The following is an external-validation workstream, not a directive to implement all research again.

### H1 — benchmark placement alternatives and critical path

Compare CPU-only, GPU-only where model fits, ordinary static offload, static GPU-resident hot experts with cold CPU execution, and adaptive policies only if existing work or measured headroom warrants. Keep same weights/quantization and semantics; when formats differ, compare quality and task-rate explicitly. For MoE, measure per-layer routing trace, expert popularity/stability, unique expert bytes, reuse across speculative positions and requests, shared expert behavior, CPU and HBM effective traffic, activation transfer size, per-expert execution time, synchronization, token critical path and queue interference. Include KV/cache and scratch in HBM residency budget, not just weights. Static popularity derived on held-out traces, not benchmark leakage. Report cold/warm, short/long context and concurrency regimes.

Model token time by actual dependency DAG: serial routing/control and barriers plus overlap-limited CPU work, GPU work and link transfer; a `max(CPU,GPU,PCIe)` expression is only a best-case bound for independent overlap, not a prediction. Account separately for CPU computation, activation movement, expert-weight migration, GPU kernel launch and dispatch. Avoid per-token whole expert transfers when their amortization cannot pay. Compare measured PCIe throughput and latency, not advertised link bandwidth. Do not assume coherent shared memory between discrete cards and EPYC. Trace actual copy/compute overlap, pinned-memory costs and peer transfer topology. Test resident vs streaming versus CPU execution; only advance a predictive policy if control beats static on end-to-end wall time and quality.

### H2 — speculative verification

Use existing native MTP/DFlash/DSpark configurations as baselines, including finite-temperature correctness where appropriate. Profile draft depth, verification prefix cost curve, accepted length, draft/target time, scheduler overhead, unique expert loads and HBM/DRAM traffic. Audit whether existing DSpark confidence head is actually wired into scheduling; no claim that it is absent or used without code trace. Confirm cost-table index/units against profiled curve if relevant. Compare fixed depth, current scheduler, confidence-aware hardware-cost scheduler and expert-aware adaptive verification using existing handoff gates. Distinguish exact speculative sampling from heuristic pruning. Do not attribute an artifact or quality change to kernel speedup. Test acceptance drift, distribution correctness and wall throughput. Add routing prediction/prefetch or cross-request coalescing only if existing evidence warrants and the exact schedule stays correct. Do not revive rejected research without new measured premises.

### H3 — portability and contribution boundary

MI350P's larger HBM changes the residency optimum, not just raw speed. Compare equal working sets across MI210 and MI350P first, then each device's best feasible resident config; separately report capacity-enabled cases, no apples-to-oranges speedup. CPU-only reference and measured per-device roofline are required. Prove latency vs throughput trade-off and multi-request impact on EPYC resource contention. Prefer minimal llama.cpp implementation or documented reproducible research; upstream to vLLM only if semantics and scheduler interfaces align, AITER only for reusable operator, runtime only for demonstrated underlying defect. Publish nulls and conditions where CPU cooperation loses. Gate: no development beyond bounded feasibility without measured improvement over strongest simple baseline. Keep hardware access as an explicit dependency only for rows that need it.

## 8. Publication pipeline: ROCm Blogs and AMD AI Lab

AMD [resources](https://developer.amd.com/resources/) and [ROCm Blogs](https://rocm.blogs.amd.com/index.html) publicly invite external submissions. [ROCm/rocm-blogs](https://github.com/ROCm/rocm-blogs) README welcomes external contributions subject to editorial discretion but also contains an August 2026 migration notice. Verify the current canonical submission path, repo archive state, user guide, template, metadata, figure and review requirements before opening an issue or PR. If migrated, follow official link or ask the program manager; do not blindly post to the historical repo. Acceptance is not guaranteed.

**Checked 2026-12-04.** The canonical home for the article is a blog section of `epyc-web`. `ROCm/rocm-blogs` is live (not archived, pushed 2026-12-03); its README still carries the August migration notice and points to an AMD-internal wiki for process and style. Its public README, metadata guide and PR template state no exclusivity or prior-publication rule, and the repo has no licence file. Submission is an issue from the `blog-create` template, then a PR. The PR template has a CI-enforced legal review: any performance claim needs legal clearance (a measured percentage with a legal footnote, or no relative claim), and the clearance route is written for AMD employees. A benchmark article from an external author therefore needs an AMD-side sponsor; ask the exclusivity and sponsorship questions through the developer-program contact before submitting. Coordinate with the operator for dual publication on the project's site/X and respect AMD's editorial/licensing terms.

| Article proposal | Evidence needed / positioning | Sequence |
|---|---|---|
| Approaching the Memory Bandwidth Roofline for Quantized LLM Inference on AMD EPYC | v11 CPU lineage, current-era preflight, byte model, isolated levers, negative results; coordinate editorial fit for CPU-centric article | First candidate alongside GPU |
| Optimizing Low-Batch LLM Decoding on CDNA2 | MI210 HIP operator-level proof plus end-to-end paired runs, achievable HBM bandwidth and realistic quantization | First ROCm-focused candidate |
| Hardware-Aware Speculative Decoding on AMD Instinct Accelerators | depth cost curves, acceptance, correct sampling, wall time and architectural portability | After verified data |
| Extending LLM Inference Beyond HBM Capacity with Heterogeneous EPYC–Instinct Execution | actual hybrid execution and transfer/placement control; not mere capacity claim | After hybrid gates |
| Expert-Aware Scheduling for Hybrid CPU–GPU Mixture-of-Experts Inference | held-out routing traces, static vs adaptive control, critical path and robustness | After H1/H2 evidence |
| Optional: Agent-Assisted Kernel Optimization with Reproducible Gates on AMD | actual retained AutoKernel method, provenance, nulls and independent reviewer; acknowledge parked search and human ownership | After first article |

- [ ] Select one initial topic using evidence completeness, AMD audience fit, reproducibility and novelty. Favor a GPU-centered MI210 article if CPU-only scope not appropriate for ROCm Blogs. First draft should make one specific claim, not summarize all work.
- [ ] Create claim ledger: sentence/figure → exact receipt → model+recipe+SHA → protocol and reps → units and uncertainty → caveats. Use historical numbers only with their era and supersession annotations. The INF-70 older recipe-to-recipe ratios have explicit caveats and are not isolated kernel speedups; do not publish without reviewing primary evidence. No headline drawn from stale README throughput, invalid cross-era comparison or retired champion. Reproduce key plot from raw data. Include speedup and absolute units, axes and uncertainty; label theoretical vs sustained ceilings.
- [ ] Draft technical article: abstract, why problem matters, system/config, baseline, mechanism and minimal code, correctness, measured results, roofline, applicability limits, reproduction, links and credits. Include practical instructions to reproduce on supported hardware and what to do if architecture unsupported. No confidential data, tokens, private URLs or proprietary model weights; verify repository visibility, license and author approval. Use vendor trademarks correctly, no AMD endorsement implication.
- [ ] Independent technical and editorial review. Ensure every public-facing claim and file is cleared, verify third-party licenses and authorship. Confirm whether AI-assisted content requires disclosure. Prepare issue/PR and social snippets but do not publish without approval. Post-submission maintenance and responses are operator-coordinated.

## 9. External communication deliverables

Produce a small technical brief for `ai_dev_program@amd.com` (project overview, 1–2 best independently validated results, exact links, upstream candidates, collaboration ask); separately prepare a compute request for `devcloudrequests@amd.com` or current cloud contact with specific job plan and capped credits. Ask for AITER/ROCm performance engineering contact, cross-architecture CI guidance and editorial contact. Ask explicitly whether MI350P evaluation boards, qualified dev systems, loan programs or dedicated remote EPYC+MI350P systems are available; never imply that these are standard developer program benefits. Avoid asking for multiple cards before the first case demonstrates value. Clarify what is known, what is a hypothesis, and what access would enable. Use public X profiles and repository links supplied by operator; no automatic outreach.

## 10. Exit criteria, reporting and integration

- [ ] Shared candidate register covers llama.cpp and AITER with evidence-backed disposition; the other six targets get a row only when a selected candidate's root cause points there. At least three CPU / three GPU candidates or explicit reason fewer qualify.
- [ ] One selected patch or correctness fix prepared against actual upstream HEAD in a separate branch/worktree, G0–G5 passed for declared scope, with PR draft and missing hardware disclosed. If no candidate survives, provide bounded negative findings and select a supported alternative rather than manufacturing a PR.
- [ ] One AITER issue drafted with semantic mapping, architecture support census and MI210 evidence, naming the exact maintainer/hardware dependency. No hard requirement to force a port.
- [ ] Reusable evidence package and independent review complete, including production-era discipline and license review.
- [ ] One publication outline/claim ledger, canonical submission route verified, plus ranked backlog of other article proposals.
- [ ] MI350P/MI300X/MI350X validation matrix and scoped hardware proposal, with explicitly separate hybrid track and actual access status.
- [ ] Existing handoffs updated by their owners, no stale duplicate queue rows, native wrap-up and durable evidence links. Operator decision packet contains only genuine decisions (publication, DCO, external contact, hardware agreement or protocol ratification); continue all other independent preparation.

**Stop condition:** the immediate program ends at submission-ready evidence, one patch/issue and one publication/validation packet, or a documented bounded external blocker. Upstream review, merge and hardware access are not under agent control and are not required to claim that preparation is complete. Further rounds should be authorized/owned through the existing handoff structure. Track outcomes from real external responses rather than assuming success.

**Next:** coordinator — run source and overlap preflight, dispatch AMD-UP-1 through AMD-UP-6 under current governance, select first upstream candidate on evidence. Do not change production.

### Dec 7 2026 Research Intake — Monitors & Closures (Stage 4)

- **K4 (2026-12-07 Dec 7 intake closure — INF-88 upstream overlap refresh, `intake-2962`, `3628`, `3633`, `3652`, `3659`):** Upstream merged `#33707` (3-op HC-post fusion) and `#32867` (CDNA2 DPP scan; `HIP-DPP-PREFIX-SUM-GFX90A-1` produces MI210 confirmation draft) and opened `#33953` (BF16 uint4 mmvf); AMD Repo2Reproduce (`2612.07445v1`, MI355X/MI325X) noted as ROCm collaboration context (`research/deep-dives/intake-20261207-dec7/d01-llamacpp-qwen4-hip-prs.md`, `d03-sks-weaveprofiler-repo2reproduce-tensorlean.md`).

### Dec 16, 2026 Morning Brief (`intake-4125..intake-4167`)

*Operator-approved 2026-12-16 via [`research/deep-dives/intake-20261216-dec16/stage3-plan.md`](../../research/deep-dives/intake-20261216-dec16/stage3-plan.md).*

- [x] **AMD-UP-HIP-PR-BENCH-CORPUS-1** [non-inference] Mine a frozen sample of merged `llama.cpp` HIP performance PRs into reproducible source/gold task packages with infrastructure fingerprints, paired gold-vs-solution validation, and anti-cache/input-isolation checks lifted from `SWE-KERNEL-BENCH` (declining NVIDIA-only `swe-kernel-bench-harness` as a runner; recording all extraction/execution failures and measured regressions honestly).
  - ✅ 2026-12-16 CLOSED (`epyc-inference-research@58d928857`, `scripts/analysis/hip_pr_bench_corpus.py`, `tests/test_hip_pr_bench_corpus.py` `4/4` PASS, `0` ruff, `data/2026-12-16/AMD-UP-HIP-PR-BENCH-CORPUS-1.json`): Mined 7 real merged `llama.cpp` HIP PR patches verified bit-for-bit against local git history with `gfx90a` infrastructure fingerprint, paired gold-vs-solution offline diff/syntax validator, SWE-KERNEL-BENCH anti-cache/input-isolation guards, explicit declination of NVIDIA-only `swe-kernel-bench-harness`, and honest failure/regression/not-run accounting. [no-belief: offline-corpus]
      · done when: Frozen MI210 HIP PR task manifest + validator script pass on >=5 merged HIP PRs with full failure/regression accounting.
      · gate: none        · inputs: `research/deep-dives/intake-20261216-dec16/d03.md` `research/deep-dives/intake-20261216-dec16/w1a.md`
