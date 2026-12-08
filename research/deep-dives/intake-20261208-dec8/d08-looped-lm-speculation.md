# d08 — Looped-LM architecture and speculation

- Intake: intake-3706, 3707, 3708, 3709, 3725, 3726
- Sources: https://arxiv.org/abs/2612.03418v1 · https://arxiv.org/abs/2612.03907v1 · https://github.com/zgcagi/Recurloop · https://huggingface.co/zgcagi/Recurloop-1.3B · https://arxiv.org/abs/2612.10513v1 · https://arxiv.org/abs/2612.08211v1
- lane_head: 204d5bb540ca46a5484b8304b159790418ef9de5
- date: 2026-12-08
- Read depth: 3706, 3708, 3709 full pages; 3725 and 3726 body plus appendices (most of the reference lists skipped); 3707 main body only (appendices not read). No repo source code or weights were fetched.

## Framing questions

1. **What decision could change?** Verify width on Inkling-2-Mini + DSpark (the one looped MoE we run), and the design of CAFE-3's adaptive width controller.
2. **What transfers to MI210 / Zen 5?** Choose width by accepted tokens / (verify + draft time) measured on the device. Batch recurrence passes so shared weights are read once. Verify tree branches without letting siblings into each other's recurrent or conv state.
3. **What could overturn the headlines?** All speed results are on NVIDIA (A100, H100, H200, RTX A6000). LoopSeer's W=8 optimum is a flat plateau. SPIRIT's 2.48× is one workload on a long stream. LoopD assumes extra batch columns are nearly free, which our MI210 measurements do not show.

## Verification

### intake-3706 — LoopD

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Up to 5.76× over AR on Ouro-1.4B | PARTIAL | Table 1: 5.76× is HumanEval only; the other four are 3.54–4.36×. Batch 1, one A100, greedy, no error bars. |
| Beats LoopSpec and LoopAhead on all five benchmarks | CONFIRMED (as reported) | Table 1. Baselines are normalized to their own AR baselines. |
| Outputs bitwise identical to greedy AR | PARTIAL | §2: argued from kernels that "compute every token independently". It is a property of their kernels, not of any batched backend. |
| Needs no auxiliary draft model | CONFIRMED, with a caveat | It needs trained weights: mask embedding plus rank-64 LoRA, 24,080 sequences, three epochs (§3). |
| Scheduling is a large part of the gain | CONFIRMED | §3: alternating 2.3–2.8×, 4-block pipeline 2.8–4.8×, token tree 3.5–5.8×. |

### intake-3707 / 3708 / 3709 — Recurloop

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Beats standard and looped baselines at 113M–1.3B at matched tokens and FLOPs | PARTIAL | Table 1: aggregate scores lead at every scale. At 113M matched FLOPs, Looped beats it on MBPP+ (10.32 vs 9.79). Recurloop also decodes with 2× KV, which the match does not price. Ablations are single-seed at 113M. |
| 1.3B surpasses Qwen3.5-2B-Base | PARTIAL | Table 2: mean 55.65 vs 53.60 and all four math/code. Qwen3.5-2B leads on ARC-C, HellaSwag, WinoGrande, BBH and GSM-Symbolic. Ouro-1.4B is far higher (66.65). Training corpora differ. |
| Parallel KV keeps 87–93% of single-pass decode speed | CONFIRMED (as reported) | Table 5, one H100, BF16, batch 1, T=8: 816.6/942.9 to 148.1/159.5 tok/s. |
| Parallel KV gives +7.6 points at 1.3B | CONFIRMED | §5.4: four-task mean 52.67 under Full prefix (2), +7.57 over Standard. It costs 2× KV. |
| Release includes model code, Parallel KV inference, four checkpoints | CONFIRMED (README only) | Repo README: 20 commits; `--backend fast` needs Triton + FlashAttention 2. Code was not inspected. |
| 1.3B card: FP32 safetensors, 8,192 context, custom code | CONFIRMED | Card metadata: 5,174,434,328 bytes, `custom_code`, base model. The card lists 1,292,542,432 unique parameters; safetensors metadata says 1,293,591,008. I saw no weight license on either fetched page. |

The fetched HF page carries suggested prompts for coding agents. They are page content and were ignored.

### intake-3725 — LoopSeer

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Up to 2.37× single request, 1.47–2.22× batched | CONFIRMED (as reported) | Tables 1 and 3, H200, Inkling-2-Mini and TML-varloop (26.4B). |
| Throughput peaks at width 8 | PARTIAL | Table 19 (tok/s at W=4/6/8/10/12): MTP 256.4/279.5/281.9/273.8/264.7; DFlash-2 208.0/233.3/237.6/235.8/231.4. W=6 is within 0.9–1.8% of W=8. Offline Auto-W* picked 10 on MTP, 2.9% below the peak. |
| Trees beat linear chains | CONFIRMED, small | Table 1: +2.0% to +7.8% over linear W=8 single request. |
| Verify time is nearly invariant to tree topology at fixed budget | CONFIRMED (as reported) | Table 12: 0.1–1.1% spread over four policies, 14 regimes. |
| Flat buffers corrupt off-spine ShortConv | CONFIRMED | Table 4: BF16 top-1 agreement 88.5–91.9% flat vs 97.7–98.9% path-only. FP32 100% on 140 nodes. So "lossless" is exact-arithmetic; BF16 is not bit-identical. |
| Fixed budget beats confidence pruning | PARTIAL | Table 21: +6.6% to +21.6%, measured on a non-graphed variable-width verifier, 48 prompts. |
| Faster than 2DSD | PARTIAL | Table 2: ahead at R=3 (350.2 vs 344.1), behind at R=5 (226.4 vs 253.2). |

### intake-3726 — SPIRIT

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Acceptance-only control loses to throughput control | CONFIRMED (as reported) | Table 4 A1: average −21.2%. |
| Up to 1.74× with FP16 self-drafts | CONFIRMED | Table 1, LLaMA-2-70B TinyStories, 4× A6000 model-parallel. |
| Up to 2.48× with NF4 self-drafts | PARTIAL | §C.7: 2.465× pooled, 2.478× best of eight seeds, 1,000 TinyStories requests only. Table 5 gives 2.139× for the same task over its standard protocol. NF4 adds 4.4 GB on 13B. |
| Transfers to modern models | PARTIAL | Table 6: BF16 self-draft only 1.24–1.30× (Qwen2.5-7B, Qwen3-8B, Mixtral). |
| Preserves the target distribution | PARTIAL | Follows from verification; not tested. Table 2 CodeLLaMA-13B pass@10 is .634 vs AR .701, which the paper calls comparable. |
| Code available | NOT-FOUND-IN-SOURCE | Checklist item 5: no public code at submission. |

## Hardware and local codebase grounding

llama.cpp read-only at `/mnt/raid0/llm/llama.cpp` @ `32a68f07a`.

### LoopSeer width against our gfx90a verify routes

**The "width 6–8 crossover" premise needs correcting.** On CDNA2 the dense MMVQ→MMQ route boundary is between 4 and 5 columns: `ggml/src/ggml-cuda/mmvq.cu:727` (`ggml_cuda_should_use_mmvq`) returns MMVQ for Q8_0 and Q4_K/Q6_K/IQ4/IQ3_S/MXFP4 only at `ne11 <= 4`. CDNA1 uses `<= 6` for Q8_0. 8 is `MMVQ_MAX_BATCH_SIZE` (`mmvq.cuh:3`) and our served DFlash2 verify width, not a kernel crossover. MoE routing differs: `get_mmvq_mmid_max_batch_cdna` (`mmvq.cu:599`) keeps IQ2/IQ3 experts on MMVQ up to 8, and 9–16 can take the split16 path.

| | LoopSeer (H200, NVFP4/MXFP8 MoE) | Ours (MI210) |
|---|---|---|
| 8-column verify cost vs 1 | 1.30–1.47× AR | 27B Q8_0 weight GEMVs: 45.1 ms vs 32.5 ms, 1.39× (width 4: 46.6 ms) |
| Above 8 | W=12 loses 2.7–7.4% | DFlash2 pp8→pp16: +29.2 ms/step (+60.2%) |
| Why the knee exists | active-expert union loads more HBM | tile padding and occupancy (dense); expert union also applies to MoE |

Local numbers are from `handoffs/completed/rocm-kernel-authoring.md` (Q8-MULTICOL-GEMV-1). The two knees fall at similar widths for different reasons, so the paper is not evidence for our dense route table.

Expert-union arithmetic (top-8 of 128, independent uniform routing): 8 tokens touch about 52 experts, 24 touch 100.8 (paper's figure). Observed union at T=24 is 57–61 because of shared prefixes.

### Inkling-2-Mini is already local

- `src/models/inkling2.cpp`, `inkling2-loop.cpp`, `dflash-inkling2.cpp`; DSpark paths at `common/speculative.cpp:1524`.
- The paper's R=3 MTP taps (5, 23, 41, 48) match the taps in our INK2-PORT-2c description. The paper cites DSpark for this built-in head.
- Zen 5 result already filed (`handoffs/active/model-evaluation-queue.md`, INK2-MEAS-1; Node 1, 24 threads, 3-rep ABBA, d0 / d8k tok/s): plain 16.85 / 9.99; DSpark n=3 15.51 / 10.86; n=7 9.93 / 7.91. On this CPU the width-8 optimum does not transfer: n=7 is the worst arm.
- Trees: `common/speculative-tree.h` (AK-DTREE-1) verifies each root-to-leaf path as its own sequence with copied KV and recurrent state, so siblings cannot mix by construction. The price is duplicated prefix columns. I did not check that this path works with Inkling's ShortConv memory.
- Our sampled tree row on 27B was within the A/A band with all four cell means below 1 (0.756–0.921). With LoopSeer's own tree gain at 2–8%, building a path-lag tree kernel is not justified now.
- Our confidence-budget arm (SPEC-CONF.1 step 2, np=4, 0.968–0.982×) agrees in direction with LoopSeer's finding that per-step pruning does not pay.

### SPIRIT against MTP/DFlash k-selection and CAFE-3

| Element | CAFE-3 as specified | SPIRIT adds |
|---|---|---|
| Objective | acceptance EMA and round-time EMA per window size | committed tokens / wall time per window (same quantity) |
| Prefix-length drift | not stated in the box | affine latency-vs-prefix fit, re-based to a reference length, clip 0.5–2.0 |
| Switching rule | probe-before-veto, re-probe with back-off | confidence bounds (≥3 windows per arm, 5 to confirm, c=2) |
| Workload shift | not stated in the box | request-head z-score on throughput and acceptance, then stay / switch / refine / restart |
| Per-step signal | position-0 draft probability | none |

SPEC-CONF.1 step 1 found a cumulative confidence product at AUROC 0.938 vs 0.745 for the CAFE-3 EMA, a per-step signal SPIRIT lacks. SPIRIT's pieces suit slow arms (n_max, p_min, drafter choice), not per-step width.

Layer-skip drafting itself: **MI210** would need a second graph per skip pattern, defeating HIP graph reuse, and an NF4-like second weight copy. **Zen 5** decode is bandwidth-bound, so a half-depth draft still streams about half the weights per drafted token; our SPEC-PIT note already records a configuration where speculation lost to plain decode on a CPU pocket. Skipping layers in GDN hybrids would also need separate recurrent state. Decline.

### LoopD and Recurloop

- **MI210:** LoopD's gain rests on k extra mask columns being almost free. Our dense verify pays about 1.4× at width 4–8, so its A100 ratios should not be assumed. Portable pieces are the schedule (draft in the same step that advances deeper loops) and fusing LoRA into the linear kernel. For MoE, LoopSeer reports that mixing passes in one batch enlarges the expert union (3.6–3.8% core latency).
- **Zen 5:** the same logic applies more strongly. Parallel KV (K passes as one batch) reads shared weights once, which fits a bandwidth-bound host, at K× KV. I have no CPU measurement for either paper.
- **Port cost:** Recurloop needs a new architecture (two-stream Dynamic Hyper-Connections, cross-token state, per-pass and per-iteration KV). I saw no GGUF or llama.cpp support in the fetched pages. It is a 1.3B base model with no role in our stack.

## Derived Actionables Ledger

| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-D08-1 | intake-3725 | speculative-decoding.md | Probe: Inkling-2-Mini + DSpark on MI210, n_max 3/5/7 (widths 4/6/8) vs plain; log round time and accepted tokens; look at half the blocks and stop if flat. Use as CAFE-3's best-static input, no new controller. | MI210 |
| A-D08-2 | intake-3725 | speculative-decoding.md | Monitor: path-only ShortConv tree verify. Revisit only if linear width tuning is exhausted on Inkling. | MI210 |
| A-D08-3 | intake-3725 | model-evaluation-queue.md | Monitor: stage-aligned tap remap, only if we serve a loop count other than the drafter's. | both |
| A-D08-4 | intake-3726 | speculative-decoding.md | Probe (offline first): replay recorded round logs through CAFE-3 with prefix-length de-trending and confidence-bound switching; keep only if it picks better widths. | MI210, Zen 5 |
| A-D08-5 | intake-3726 | speculative-decoding.md | Decline: layer-skip and NF4 self-drafts. | both |
| A-D08-6 | intake-3706 | speculative-decoding.md | Monitor: LoopD drafter; trigger is serving a dense looped target. | both |
| A-D08-7 | intake-3707/3708/3709 | model-evaluation-queue.md | Decline port and evaluation; keep Parallel KV as a pattern. | both |

## Dive-Surfaced Sources

All IDs observed in the fetched text; "new" means not found in `research/intake_index.yaml` at lane_head.

| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| arXiv 2609.17184 (LoopSpec, new) | 3706 | Baseline cross-depth pipeline and its cost model | ingest-and-dive |
| arXiv 2610.21594 (LoopAhead, new) | 3706 | The token-tree scheduler LoopD builds on | ingest-and-dive |
| arXiv 2609.29812 (FlashLoop, new) | 3706 | Per-loop compute and KV reduction without training | ingest-and-dive |
| arXiv 2611.24301 (LoopCache, new) | 3725 | Long-context cost of per-pass caches in self-speculation | decline |
| arXiv 2611.13017 (Multi-future drafting, new) | 3725 | Tree verification with conv windows on hybrid kernels | decline |
| arXiv 2608.08888 (Full-bandwidth Transformer, new) | 3707 | Cross-token feedback baseline | decline |

Artifact audit: clean
