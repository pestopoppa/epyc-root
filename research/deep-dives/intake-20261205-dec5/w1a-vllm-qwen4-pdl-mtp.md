# W1-A deep dive: vLLM Qwen4-35B-A3B (PDL, MTP, N-gram host table), recipe page, @gaunernst inline post, llama.cpp PR #33702

- **Date:** 2026-12-05.
- **Lane head:** `d6f22d341b7830db458b517f1aaf3f8b1913129d`.
- **JSON:** `/mnt/raid0/llm/tmp/dive-dec05-2026/wave1_shards/wave1a.json` (33 anchors; every anchor checked with `check_quote.check`: found and numeric_ok).
- **Scratch:** `/mnt/raid0/llm/tmp/dive-intake-3513/`. It holds `fig3/` (Figure 3 page plus `fetch_fig3.sh`) and `scripts/` (every analysis script next to its `*_output.txt`).

## Per-entry findings

### intake-3513: vLLM blog, Qwen4-35B-A3B day-0 support

- **Verification and verdict:** dive-verified, FULL read. Credible vendor self-report; a WebSearch found no independent replication.
- **Speed:** on one B300 with FP8 weights:
  - 1 concurrent request: 514 output tok/s per request, P50 TPOT (time per output token) 1.91 ms, P50 TTFT (time to first token) 46 ms.
  - 4 concurrent requests: 336 tok/s per request.
  - Workload: SPEED-Bench qualitative prompts, temperature 1.0, top-p 0.95, top-k 20.
- **What "2.25 tokens accepted per step" means:** 1.91 ms × 2.25 = 4.30 ms, which matches the source's "about 4 ms" per step. So 2.25 is the number of tokens emitted per verify step *including* the bonus token (about 1.25 of the 3 drafts accepted). It is not 2.25 drafts accepted.
- **N-gram table:** 20B parameters. It would take 20.5 GB of GPU memory with FP8 weights (41 GB with BF16), so vLLM keeps it in pinned host memory. Each token reads only a few rows. On **NVIDIA only**, those rows are gathered over a side stream while the layer before the N-gram layer runs.
- **Sampling masks for MTP (multi-token prediction) verify:** the old kernel ran one program per token, so a 4-position verify step could use at most 4 of the B300's 148 SMs. The new kernel splits each token's vocabulary across programs and keeps the result exact (vLLM PR #66792).
- **MTP draft graph:** draft steps 2 and 3 now replay as one CUDA graph, because the indexer metadata is updated in place on the GPU (vLLM PR #58449).
- **PDL (programmatic dependent launch):** decode is a chain of short dependent kernels. Each kernel moves its independent work (setup, weight loads) in front of `griddepcontrol.wait` and signals `launch_dependents` early. On the gated-residual chain, three kernels are resident at once. The same treatment is applied to the Gated DeltaNet chain (convolution, recurrence).
- **Batch-invariant RL:** 0 / 682,536 bit mismatches over 10 DAPO steps on 8×GB200.
  - Throughput with batch invariance on, as a share of throughput with it off: 92.7% for RL rollout at c=32, 89.2% at c=64, and 88.5% / 79.4% for uncached 8K-in/1K-out at c=1 / c=32.
  - With it off, 97.8% of tokens diverge between rollout and trainer.
- **AMD:** MI350X and MI355X only, using AITER and FlyDSL kernels, with `--monokernel` running small decode steps as persistent kernel launches. MI300, MI210 and gfx90a are not mentioned anywhere.

### intake-3514: vLLM recipe page (re-scored; it is NOT superseded)

- **Verification and verdict:** dive-verified, FULL read. This is a distinct companion page; Stage 1 was wrong to call it superseded.
- **Facts it adds that the blog lacks:**
  - `--monokernel` runs decode steps of up to 16 rows (4 requests with MTP) as persistent launches: −22% per decode step at concurrency 1 on MI350X/MI355X.
  - Routed experts are served as MXFP4 on MI350, and MTP drafts with an FP8 lm_head.
  - GPU-resident weights take 39.7 GB (FP8) / 72.7 GB (BF16).
  - Host RAM for the N-gram table: 20.5 GB (FP8) / 41 GB (BF16).
  - Sampling: thinking mode uses temperature 1.0, top-p 0.95, top-k 20. Thinking off uses temperature 0.7, top-p 0.8, top-k 20, presence penalty 1.5.
  - The Ascend preset sets `--engram-config` with `cpu_offload`.
- **Page inconsistency:** the header says "8× B300 · Tensor Parallel", but the command uses `--tensor-parallel-size 1`.

### intake-3536: inline @gaunernst post

- **Verification:** stage1-unverified. It is an inline source with no retrievable artifact, so it has no anchors.
- **Corroborated by the vLLM blog and the Figure 3 page:** only claim 1. A kernel signals its dependents before its own wait, which lets three kernels be resident at once.
- **Not found in any source:** "PDL is not always free", "the launch attribute is independent of griddepcontrol", and "cross-layer overlap is limited".
- **Contradicted in scope:** "no megakernel" holds only for the NVIDIA path. The AMD path uses `--monokernel` persistent launches.

### intake-3520: llama.cpp PR #33702

- **Verification and verdict:** dive-verified, FULL read. Forward-port it.
- **What changed:** the MTP `eh_proj` input is `[2*n_embd, hc, n_tokens]`. CUDA ran it as `n_tokens` matmuls of `hc` = 4 columns, each reading the whole weight. The PR reshapes the input to 2D, so it is one matmul.
- **Measured effect (DGX Spark GB10, Q4_K_M trunk, best of 3):**
  - It is a **prefill** fix. The `eh_proj` step cost 5.7 ms per 512-token ubatch, about 90 ms of an 8k prefill.
  - Prefill overhead of MTP versus no MTP, Q8_0 MTP head: +9.2% → +6.9% at 2048 tokens, +9.5% → +7.3% at 8192 tokens.
  - Q4_0 MTP head: +7.0% → +6.2% and +7.6% → +6.3%.
  - Decode speed and acceptance are unchanged, and the generated text is the same.
- **Scope of the change:** one file, `src/models/qwen4exp.cpp` (+4/−1). That is backend-agnostic graph code, **not** ggml-cuda, so it applies to HIP and CPU too.
- **Merge:** merged 2026-12-05T03:13:39Z as `a105b192467c`. No b13004 release tag appears in either source file.
- **In-house status:** the fix is absent from v11 `32a68f07a` (`qwen4exp.cpp:521`), from v12-unified `96dc34adc` (`:521`) and from S1 hip-fuse `23309c0d1` (`:596`). All three still call `build_lora_mm(eh_proj, concat, …)` on the 3D concat.

## Operator-claim checks

| # | Claim | Status | Evidence |
|---|---|---|---|
| a | 514 tok/s at c=1, TPOT 1.91 ms, 336 at c=4, MTP-3 2.25 per step | CONFIRMED | B300 table; 2.25 = tokens per verify step including the bonus token (1.91 × 2.25 ≈ 4.3 ms ≈ "about 4 ms") |
| b | 20B N-gram table in pinned host memory, side-stream gather during the preceding layer, 20.5 GB on GPU | CONFIRMED | Host-memory paragraph; side-stream gather is **NVIDIA only** |
| c | Vocab-split exact top-k/top-p masks; MTP steps 2–3 as one CUDA graph | CONFIRMED | #66792, #58449 |
| d | 0/682,536 mismatches at 92.7% throughput; 97.8% divergence with batch invariance off | PARTIAL | 92.7% is the best of four ratios (79.4–92.7%); BF16 weights |
| e | ROCm on MI350X/MI355X only (AITER/FlyDSL, `--monokernel`), not gfx90a | PARTIAL | MI350X/MI355X confirmed; gfx90a is excluded only by omission; MXFP4 experts and FP8 lm_head have no gfx90a MFMA |
| f | Figure 3 shows a before/after timeline with launch gaps, prologue overlap, 3 resident kernels and a "saved" delta | PARTIAL | See below: right in content, but there are **no units and no numbers** ("Schematic, not to scale.") |
| g | PR #33702: shape, one 2D matmul, decode unchanged, test-llama-archs, b13004, shared ggml-cuda code | PARTIAL | b13004: NOT FOUND. "ggml-cuda code": OVERTURNED (only `src/models/qwen4exp.cpp` changes). The rest is confirmed. |

**What Figure 3 actually is.** The blog embeds `/blog-assets/interactive_pages/qwen4-pdl.html`, an inline SVG page, not an image. Its `.txt` extraction has no alt text. Read copy: `/mnt/raid0/llm/tmp/dive-intake-3513/fig3/qwen4-pdl.html`, sha256 `4c89c8c8…abf8`.

- **Kernels:** "Combine + norm", "Down + SiLU", "Up + gate mix", "Router GEMM".
- **Legend:**
  - setup and weight loads, before the wait (the "prologue");
  - work on the previous kernel's output;
  - launch gap;
  - signal (`launch_dependents`).
- **"Without PDL" lane:** one lane, back to back. A launch gap of 30 abstract units comes before each of the last three kernels, and each kernel's weight load comes after that gap.
- **"With PDL" lanes:** one lane per kernel.
  - Combine + norm signals at t=6.
  - Down + SiLU sets up at t=16–40, waits, computes at t=120–400, and signals at t=330.
  - Up + gate mix loads at t=330–350, signals at t=350, and computes at t=400–490.
  - Router GEMM prefetches at t=350–395 and computes at t=490–580.
  - A "3 kernels resident" box spans t=350–400.
- **"saved" bracket:** spans from t=580 to t=740 and carries **no number**. The 160/740 drawing units must not be quoted as a speedup, because the page says it is not to scale.

## Dashboard Figure-3 evaluation

The question is how to put a Figure-3 style before/after kernel strip into the Kernel Breakthrough Ledger. Each in-house fact was re-verified in the lane worktree at `d6f22d3` and in `epyc-inference-research` (main).

| Integrator fact | Re-check | Status |
|---|---|---|
| `catalog.json` levers = 28 rows, keys `{step, commit, surface, title, impact, gate, verdict}` | 28 rows with exactly those keys; `lever_history_eras` has 12 eras / 88 items | CONFIRMED |
| `catalog.json` is generated by `export_amd_ai_lab.py` from `serving_scoreboard.json` | README.md:24-35 says so. But the lane's `data/serving_scoreboard.json` has **8 levers / 6 eras**, with no `verdict` key. `catalog.json` has 28 / 12, matching `epyc-web/data/catalog.json`, which was mirrored by hand in `5c3fc1bfd`. `build_public_catalog` assigns `"levers": pub["levers"]` (export_amd_ai_lab.py:53-90), so **running the exporter today would drop 20 levers**. | OVERTURNED (drift) |
| A new field needs exporter changes | Not needed: lever dicts pass through. Only `handoff` is popped, and any `internal`/`internal_store` keys are stripped recursively (`strip_internal`, :40-50), so receipt paths can live in `chain_timeline.internal` | NARROWED |
| `renderLevers` at app.js:557 | Confirmed. Rows are built in `renderLeverRows` (app.js:527-555): 6 `<td>` cells, concatenated into `innerHTML`, values through `esc()`; `verdict` is not rendered | CONFIRMED |
| Wave 16A piggyback GEMV and "R1 O(N) launches" are not catalog levers | Confirmed. **Wave 16A** is `5eca1729e`, from the Dec 4 S1 Qwen4 campaign. Its receipt is on branch `s1-wrapup32-w16a` (EIR `67c53924e`, aggregates only): `qwen36_launches_64tok [36846, 34961]` = **−29.5 launches/tok, not the −40 stated while it was in flight**. **"R1 O(N)"** is Wave 7D-R1 `shexp9` plus a *host-side* O(N³)→O(N) graph-order fix in `ggml_cuda_shexp9_order` (progress/2026-12/2026-12-04-antigravity-s1-gpu.md:163-168). That is a CPU stall, not a launch-count lever. Only the "23-op MoE+shexp mega-fusion" (C27-r9-GPU `273ee24c3`, levers[4]) is a catalog row. | CONFIRMED |
| Committed rocprofv3 receipts are aggregates only; per-dispatch traces = 2 nemo files | The Wave 7 Ink2 receipt is aggregate-only (total_kernel_ms, steady_gpu_idle_pct, top15 per kernel). Committed per-dispatch files number **3**: nemo pass-B and pass-L, plus `autokernel/prior_art/ak-del-1-…/rocprof_normalized.csv` (9 dispatches, July). | NARROWED |
| start_us/dur_us per lever needs NEW captures | **OVERTURNED in part.** There are **89 uncommitted `kernel_trace.csv` files** under `/mnt/raid0/llm/tmp/s1-q4-fuse/`, including on/off pairs for Waves 14B-Fix and 17E, and `wave16_a_gate` with ON only. `/mnt/raid0/llm/tmp/c26-campaign-20261130/w5_ink2_trace_{off,on}` reproduces catalog lever "Wave 5 (Ink2+35g)" **exactly**: all-queue summed kernel time 3,581.8 → 3,346.2 ms, dispatches 122,555 → 114,280 (`scripts/allqueue_sum.py`). All of these sit in scratch, which is not durable. | OVERTURNED (in part) |
| prologue_us is not observable | Confirmed: no intra-kernel markers in kernel trace | CONFIRMED |

**New measurement: the "launch gap" bar cannot be measured on MI210 either.** In every trace checked, consecutive dispatches on the same queue *abut*: Start[i+1] − End[i] is exactly 0 ns for almost all pairs (`scripts/gap_exact.py`, `scripts/gap_exact_output.txt`, `scripts/scratch_trace_gaps_output.txt`):

| Trace | Pairs exactly 0 ns |
|---|---|
| nemo pass-B (HIP graphs ON per RUN_RECORD.json) | 293,782 / 294,789 (99.66%) |
| nemo pass-L | 521,036 / 523,123 (99.6%) |
| Wave 16A Q4 | 43,270 / 43,470 (99.5%) |
| Wave 14B-Fix off | 43,271 / 43,470 (99.5%) |
| Wave 14B-Fix on | 43,267 / 43,470 (99.5%) |
| Wave 16A Q3.6 | 33,159 / 34,590 (95.9%) |

- In the Wave 16A Q3.6 trace, 686 pairs overlap, by a median of 170 ns and at most 2.2 µs. That is too small and too rare to read as designed overlap.
- Gaps of 100 µs or more (about one per decode step) mark step boundaries.
- Overlap between queues is **0.0%** in the nemo traces (`scripts/xqueue_overlap.py`).

So whatever a dependent boundary costs on gfx90a is **inside** the reported `dur` of the kernels. The strip can show fewer dispatches and shorter durations, but not a gap or a prologue.

**What replaces "prologue overlap" on gfx90a (HIP has no `griddepcontrol`; same-stream kernels serialize):**

1. **Fusion.** Remove the boundary entirely: Waves 16A, 22 and 23, and the 4-op tail fusion. On the strip this shows as N bars collapsing into one, with a ghost outline where the removed dispatches were.
2. **Prefetch inside a persistent kernel, before an in-kernel barrier.** The kernel issues the next stage's weight loads before spinning on an atomic generation barrier. This is the Wave 14B-Fix pattern and the closest analog of "load weights, signal, then wait". It is visible only as a shorter `dur` in a kernel-level A/B.
3. **Running independent branches on a second stream.** This is not used today; the traces show 0% overlap between queues.

The quantity that can be measured is `saved_us` = Σdur(before) − Σdur(after) over a matched window, with n windows.

**Minimal design:**

- **Fields derivable today:** kernel name, `start_us`, `dur_us` (relative to the window start), `launches` per window, `span_us`, `saved_us` and `n_windows`. Not derivable: `prologue_us`, and the launch gap (it is 0 by construction).
- **Data source:** before/after rocprofv3 `kernel_trace.csv` pairs on the same binary with an env toggle, joined by **commit SHA**. Do not join by wave label: "S1 Wave 23" in C27-r9 and `s1-q4-fuse/wave23_*` are different levers.
- **Window:** one decode token, delimited by the 100 µs-or-longer step gaps, as the median over n tokens. Alternatively one MoE block, anchored on a kernel-name regex.
- **Schema location:** `levers[].chain_timeline` in `data/serving_scoreboard.json`, after the 8-vs-28 drift is fixed. Until then it goes in the effective source, `epyc-web/data/catalog.json`.
- **Schema:**
  ```
  {schema:"amd-ai-lab.chain_timeline.v1", unit:"us", window, shape,
   before:{commit, launches, span_us, kernels:[{k,start_us,dur_us}]},
   after:{…}, saved_us, n_windows,
   internal:{before_trace, before_sha256, after_trace, after_sha256}}
  ```
- **Generator:** a new stdlib script, `scripts/dashboard/chain_timeline_from_rocprof.py`. The exporter needs no change.
- **Render:** in `renderLeverRows`, when `l.chain_timeline` exists, add a `<tr class="lever-chain"><td colspan="6">` containing a static two-lane SVG. Each bar is a kernel (name through `esc()` in a `<title>`), dispatch boundaries are ticks, and a "saved" bracket is labeled with the measured `saved_us` and n. There is no launch-gap fill and no prologue fill.
- **Rows that qualify:**
  - Now: "Wave 5 (Ink2+35g)" `cc512e8cd`, which has a reproducing trace pair.
  - After one OFF capture: Wave 16A (once it becomes a catalog row).
  - After locating or recapturing the `d3c836d57` → `273ee24c3` pair: the C27-r9 23-op mega-fusion. No trace directory for that pair was found by name.
  - "R1 O(N)" is a host-side stall. It belongs in a step-gap view (gaps of 100 µs or more), not in a kernel-chain strip.

## Performance principle × hardware

| Principle (source) | MI210 gfx90a | EPYC Zen 5 |
|---|---|---|
| Hoist prologue and weight loads ahead of the dependency point; signal early (PDL, intake-3513) | No griddepcontrol, and same-stream kernels serialize. Port it as fusion, or as a persistent kernel that issues next-stage loads before the atomic generation barrier (Wave 14B-Fix pattern; co-residency limited by occupancy). Cost: one fused kernel per chain. Gate: per-boundary µs in a microbenchmark (D5-W1A-04). | N/A as a launch problem; the thread pool is persistent. The analog is software prefetch of the next op's weights before the barrier; decode is bandwidth-bound, so expect a small gain. |
| Host-resident n-gram table, gathered early on a side stream (intake-3513) | Row ids are computed host-side in `llm_graph_input_ple::set_input` (`qwen4exp.cpp:1556-1626 @ 23309c0d1`; single PLE layer `:72`), so the gather can move into `set_input` and fill a small pinned staging input. That removes the mid-graph CPU GET_ROWS split. A few rows × 72 B (IQ4_NL, 128-wide) per token is negligible over PCIe Gen4 (D5-W1A-03). | Native: the table lives in DDR5 and the GET_ROWS cost is small (the analogous DS41 Engram gather measured 0.009% of decode). |
| Vocab-split exact top-k/top-p for verify (intake-3513) | Already present: two-pass `k_top_k_fast_p1/p2` (`ggml-cuda/top-k.cu:235-278 @ 23309c0d1`, grid nb × nrows) alongside the single-block `k_top_k_radix`. The question is whether MTP verify uses the split path (D5-W1A-05). On wave64, keep per-WG top-20 candidates in LDS or registers, then merge. | Per-thread vocab chunks, a top-k of 20 each, then a merge; top-p over 20 candidates is trivial. |
| One graph for later MTP draft steps (intake-3513) | HIP graphs are already ON in-house. Check for host gaps between draft steps before porting. | N/A. |
| Persistent decode for ≤16 rows (intake-3514, −22% per step) | Same as the first row: a persistent kernel with an atomic barrier. | N/A. |
| Collapse broadcast batch dims before a GEMM (intake-3520) | Graph-level change, applies as-is. Effect on HIP prefill not measured. | ggml-cpu re-reads src0 for each ne12; the weight (2·n_embd × n_embd) is probably L3-resident, so expect a smaller gain (estimate). |
| NVFP4 KV / MXFP4 experts / FP8 lm_head | No FP4/FP8 MFMA; would need software dequant plus accuracy re-validation. Do not port. | Same. |

## Per-claim verdicts (summary)

| Entry | Claims | CONFIRMED | PARTIAL | NOT-FOUND | Notes |
|---|---|---|---|---|---|
| intake-3513 | 14 | 13 | 1 (92.7%) | 0 | Narrowed: 2.25 per step, side stream NVIDIA-only, Figure 3 schematic |
| intake-3514 | 8 | 8 | 0 | 0 | Header/command TP inconsistency |
| intake-3536 | 5 | 1 | 1 | 3 | Inline source, unverified |
| intake-3520 | 8 | 8 | 0 | 0 | Operator's "ggml-cuda" framing overturned; b13004 not found |

## Derived actionables

| ID | Disposition | Owner | Action |
|---|---|---|---|
| D5-W1A-01 | immediate | engineering-hygiene-backlog.md#track-amd-ai-lab-website-publication | Add `levers[].chain_timeline` v1 and an SVG row in `renderLeverRows`, with no prologue or gap fields. Fix the scoreboard→catalog drift (8 vs 28) first. Seed with Wave 5 Ink2. |
| D5-W1A-02 | immediate | kernel-champion-and-promotion.md#track-autokernel-champion-aggregate | Preserve the scratch before/after kernel traces (zstd + sha256), keyed by commit SHA. Capture the Wave 16A OFF trace. |
| D5-W1A-03 | immediate | model-evaluation-queue.md#track-model-evaluation-queue | Qwen4 MI210: move the host PLE gather into `set_input` with a pinned staging input (or a second HIP stream). Gates: split count, bit-exact logits, np=1 d1k/d32k and MTP d2. |
| D5-W1A-04 | immediate | kernel-champion-and-promotion.md#track-autokernel-champion-aggregate | Microbenchmark the per-boundary cost on the hyper-connection chain; then prefetch before the barrier inside a fused or persistent kernel. Drop if the boundary costs less than 1 µs. |
| D5-W1A-05 | immediate | speculative-decoding.md#track-speculative-decoding-mtp-refresh | Census whether MTP verify top-k uses the split kernel under temp 1.0 / top-k 20 / top-p 0.95. |
| D5-W1A-06 | knowledge_only | speculative-decoding.md#track-speculative-decoding-mtp-refresh | Batch-invariant RL costs 79.4–92.7% of throughput; no RL on this host. |
| D5-W1A-07 | immediate | model-evaluation-queue.md#track-qwen-mtp-llamacpp-port | Forward-port PR #33702 (one commit); gate on MTP-on prefill pp2048/pp8192 on MI210 and CPU 24T. |

## Dive-surfaced sources

| Source | Settles | Recommend |
|---|---|---|
| https://vllm.ai/blog-assets/interactive_pages/qwen4-pdl.html | What Figure 3 shows | decline (read in full here; schematic only) |
| vLLM PR #66792 (cited in intake-3513) | Algorithm for exact vocab-split masks | ingest-and-dive |
| vLLM PR #58449 (cited in intake-3513) | In-place MTP draft metadata | decline (specific to vLLM's host-side metadata) |
| https://rocm.docs.amd.com/projects/HIP/en/docs-7.14.0/reference/hip_runtime_api/modules/execution_control.html | Whether any HIP launch flag gives PDL-like overlap on gfx90a (the search snippet says `hipExtAnyOrderLaunch` is unsupported on GFX9xx) | ingest-and-dive |
| Inferact/zero-mismatch-rl (named in intake-3513) | Batch-invariant kernel set | decline (no RL here) |

**Not read:** the other three interactive figure pages (`qwen4-arch.html`, `qwen4-mtp-graph.html`, `qwen4-zero-mismatch-rl.html`), and the kernels in vLLM PRs #66792 and #58449.

**Adversarial search:** 2 WebSearch queries. No replication of the B300 numbers was found, and no HIP equivalent of PDL was found.

Artifact audit: clean
