# W3B: STEPQuant, ROCmPort-AI and KernelOPT repositories

Stage 1 + 2, 2026-12-07; lane HEAD `5f735f71884b8264fe1e19ae07d430ff69336808`. Partial code reviews; source-page quotes and nine machine-verified anchors are in `wave3/w3b.json`. Reported performance is author-reported, not measured here. No hardware runs or handoff edits.

## intake-3673 — STEPQuant

[Repository](https://github.com/Dreamer-Toby/STEPQuant), HEAD `6ad6c78fdf968252fd6bd05bd4b5c72d7b805f02`; expanded from intake-3666. `stepquant/core.py:5` implements FP32 decay, delta correction and readout; `adapters.py:73` recognizes `Qwen3_5GatedDeltaNet` and patches recurrent and chunk delta functions; `models.py:19` loads Qwen3.5. The implementation is more than a paper stub: `kernels/fused.py:183` updates packed state, while column and row fitting, packed reads and deferred writeback have separate implementations. CUDA-specific Triton `libdevice` is imported in `fused.py:8`; this is not evidence that the kernel runs on ROCm or CPU.

The README reports A800 task results, Qwen3.8 80.60 FP32 versus 80.59 STEPQuant@6 on a seven-task average, and analytical memory accounting with five state slots. The W2D long-generation and StateTier disagreements remain unresolved. **MI210:** a ROCm Triton/libdevice port, layout and numerical validation are required; test actual low-concurrency serving and include metadata/scale and temporary-state memory. **Zen 5:** build a CPU packed codec/update and assess vectorization and memory overhead; FP32 arithmetic is retained in the reference. No speed or accuracy transfer is established. Monitor until state memory is binding; preserve W2D FP32 running-state baseline and long decode checkpoint probe.

## intake-3674 — ROCmPort-AI

[Repository](https://github.com/tazwaryayyyy/ROCmPort-AI), HEAD `943d16cf98be135a6cb179de681d4181ce9ca300`; expanded from intake-3659. `backend/tools/static_analyzer.py` implements 12 regex categories, including literal `<32`, WARP_SIZE, shuffle/ballot masks, activemask, modulo, loop bounds, inline asm and fixed shared arrays. It is an advisory text scan, not a parser or proof of correctness. `threadIdx.x % warpSize` is flagged alongside `% 32` despite being potentially portable; `asm volatile` need not be PTX; the fixed one-dimensional shared-array regex cannot establish an access conflict or detect the suggested two-dimensional padding case. Literal 32 may be algorithmic, and scan results can match comments or miss equivalent expressions. The README's suggested nested reduction is not a generally safe mechanical rewrite; barriers and dependency/order require proof.

README results are MI300X gfx942, including reported 2.91x matmul against baseline HIP, not MI210 measurements. **MI210 gfx90a:** wave64 hazard categories are useful candidate warnings, but target, actual active-lane semantics, LDS access pattern, correctness and baseline must be checked. Compare with existing AKX/AutoKernel pre-gates before reuse; evaluate labeled positive and negative examples and coverage before any blocking gate. **Zen 5:** wavefront/LDS checks do not transfer directly; the advisory source-pattern and labeled-corpus method could inform separate AVX-512, alignment and threading checks. No CPU performance claim follows.

## intake-3675 — KernelOPT

[Repository](https://github.com/TorchedHat/KernelOPT), HEAD `3a952f5570030991a7d5cd0cebc181887e0de794`; expanded from intake-3663. W2B's ablation concerns are confirmed by inspection: `langgraph_pipeline.py:2763` sets `q_cap=0`; `memory.py:60` truncates with `memory[-capacity:]`, and `-0` means zero, so it retains all items. The skip-NCU baseline branch (`langgraph_pipeline.py:154`) sets `best_latency_ns` but omits `baseline_latency_ns`, later indexed directly at line 1735 and elsewhere; actual failure depends on path/state, so these ablations cannot establish clean component effects without repair and rerun.

`cli.py:741` creates `opt_` directories with 30-character names; `synthesis/assemble.py:38` searches 60-character names and silently falls back to original generated source on a miss. This specifically affects that assembly path and longer names, not every output path. `langgraph_pipeline.py:560` and `synthesis/llm_codegen.py` issue library-call preservation guidance, while graph tracing and E2E verification provide additional mechanisms; the existence of a prompt is not a guarantee of preserved actual dispatch. Trace, emitted source and precision must be witnessed, including any earlier compiler forcing, as W2B notes. README H200 results and its zero-regression claim are scoped to its evaluation and 3% E2E tolerance; they do not prove zero regression on all workloads.

**MI210:** replace NVIDIA NCU and CUDA/Inductor assumptions with ROCm counters and observed gfx90a dispatch; compare exact assembled artifacts and matched precision at whole-workload level. **Zen 5:** observe selected CPU path and AVX-512/NUMA/thread settings and use E22 preflight before measurements; neither device inherits H200 results. This supports W2B-3 rather than a new autonomous loop.

## Derived-actionables ledger

- **W3B-1 monitor**, intake-3673: if recurrent-state memory becomes binding, evaluate a bounded packed-state port against FP32 and long-generation accuracy on both devices, including implementation and metadata costs.
- **W3B-2 proposed**, intake-3674: compare the advisory scan to existing AKX checks on frozen labeled positive/negative source examples, including misses, false alarms and LDS patterns; report denominators before considering a blocking gate.
- **W3B-3 proposed**, intake-3675: extend W2B-3 with exact assembled-source and dispatch witnesses and matched precision; validate ablation controls before interpreting effects.

These are Stage-3 review candidates; no handoffs filed. Any later empirical screen needs a frozen input manifest and baseline, per-item raw outputs, held-out cases, failure/invalid/abstention denominators, and predeclared stop and promotion rules. No independent adversarial literature search was performed.

## Dive-surfaced sources

- [STEPQuant paper](https://arxiv.org/abs/2609.38169) — already intake-3666; W2D discusses conflicting results.
- [KernelOPT paper](https://arxiv.org/abs/2609.30059) — already intake-3663; W2B contains paper limitations.

Artifact audit: clean — nine anchors verified against retained source snapshots; no anchor marks written.
