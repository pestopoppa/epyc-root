# Sweep 2C — Speculative tool-use lineage (SPORK, AOSpec, PASTE) + agent KV eviction + vLLM batch invariance

Date 2026-12-02 · lane_head 6218fc00b · all quotes asserted verbatim against extracted texts (24 anchors).

## intake-3321 — SPORK: Self-Speculative Forking to Accelerate Agentic LLM Inference

- Verdict: **worth_investigating** · relevance high · read FULL · cred 3
- Claim 0: Tool wait consumes 16–37% of wall time in the authors' workloads (35–61% in prior reports).
- Claim 1: A probe forked at generation start predicts Qwen3-32B's next tool name with 74.6–99.6% accuracy across five benchmarks (training-free, no draft model).
- Claim 2: Three mechanisms: prefix-cache fork (D1), adaptive confidence gate (D2), partial-token accept of rejected probes as spec-decode drafts (D3); rejection falls back to serial execution.
- Claim 3: On a real-API workload D1+D2+D3 is Pareto-dominant (P95 speedup 1.06x, EM +1.5 pp).
- Claim 4: tau2-bench latency sweep: mean speedup 1.09x at 0.5 s tool floor to 1.18x at 5 s, within 2% of EQ1 cost model.
- Notes: Modest end-to-end gains (≤1.18x) bounded by tool fraction; most relevant lever for us is D1 (prefix-cache fork is cheap on llama.cpp slot copy) and D3 (rejected probe as draft). No AMD/llama.cpp evaluation.
- Reader should conclude: Training-free self-speculation of tool calls is real but its ceiling is the tool-wait fraction; worth a cheap orchestrator-side prototype only where tool latency ≥0.5 s.

## intake-3322 — AOSpec: Action and Observation Co-Speculation for Low-Latency Agent Serving

- Verdict: **worth_investigating** · relevance medium · read FULL · cred 3
- Claim 0: Lossless co-speculation of actions and observations across the agent–environment loop.
- Claim 1: Expected Value Decoding targets expected time hidden rather than hit rate.
- Claim 2: JASV verifies action and origin state against committed execution; target actions run in isolated forks containing their effects.
- Claim 3: Across four harnesses, five actor models, Terminal-Bench: 11.8–32.5% mean end-to-end latency reduction, p99 up to 42.8%.
- Notes: Needs a fine-tuned observation model and forkable sandboxes; gains grow as decoding accelerates — relevant once our GPU decode is fast. Cites SPORK (Bai et al. 2026) and PASTE (Sui et al. 2026) as action-only baselines.
- Reader should conclude: Most complete design in the lineage but heaviest infra (sandbox fork + obs model); track, do not build now.

## intake-3323 — Parallelizing Tool Execution and LLM Generation for Low-Latency Agent Serving (PASTE)

- Verdict: **worth_investigating** · relevance medium · read PARTIAL · cred 3
- Claim 0: Serving systems serialize the generation/tool loop, leaving tool latency on the critical path.
- Claim 1: PASTE reduces average task completion time by 43.5% and observed tool latency by 1.8x across deep research, coding, scientific workloads.
- Claim 2: Speculation is admitted selectively, bounded/preempted under contention, and must not expose side effects before LLM confirmation.
- Notes: Pattern-mined (history-based) predictor, contrasted by SPORK as needing historical traces. Co-scheduling idea maps to orchestrator MCP layer on EPYC.
- Reader should conclude: Largest headline gain but relies on recurring tool patterns; the non-interference/side-effect policy is the reusable part.

## intake-3324 — agent-kv-eviction: KV-cache eviction for LLM agents with shared prefix counted once

- Verdict: **worth_investigating** · relevance medium · read FULL · cred 3
- Claim 0: Seven published KV eviction policies measured on recorded SWE-agent sessions with per-session memory, as-published vs shared-prefix-keeping variants.
- Claim 1: All tables/figures rebuild from stored results without a GPU in about a minute.
- Claim 2: Four pinned models (Qwen and Llama families); the 1.5B fits 16 GB, 7B/8B need 48 GB, 14B needs 80 GB.
- Claim 3: Each run records data checksum, model revision and SHA-256 of a PREREGISTRATION.md written before the run.
- Notes: README-only read; result magnitudes not in fetched text. Preregistration + same-GPU A/B pairing is good methodology to copy.
- Reader should conclude: Useful harness and methodological template; eviction must exempt the shared system/tool prefix in agent serving.

## intake-3325 — vLLM Batch Invariance (docs)

- Verdict: **worth_investigating** · relevance high · read FULL · cred 4
- Claim 0: Batch invariance makes output deterministic and independent of batch size/order (beta).
- Claim 1: Supported on NVIDIA CC>=8.0, AMD Instinct gfx90a/gfx942/gfx950, Intel XPU with Triton.
- Claim 2: Enabled by VLLM_BATCH_INVARIANT=1; may cost performance vs default non-deterministic mode.
- Claim 3: Validated on Qwen3 dense/MoE incl. Qwen3-30B-A3B, GPT-OSS 20b/120b, DeepSeek-V3/R1.
- Notes: gfx90a explicitly supported = MI210. Directly useful for A/A noise floors and KLD gating of lossy arms; overhead unmeasured.
- Reader should conclude: Cheap to try on MI210 vLLM for deterministic eval/A-A baselines; measure the throughput tax before any serving use.

## Comparative verdict (Swan parent vs SPORK vs AOSpec vs PASTE)

- Swan (intake-3305 parent) is not in this sweep's fetched texts; comparison is against the lineage it seeded.
- **SPORK**: training-free self-speculation, cheapest to adopt (prefix fork + gate), smallest gains (1.06x P95, ≤1.18x mean). Best fit for us.
- **AOSpec**: broadest (action+observation, lossless via JASV), 11.8–32.5% mean / 42.8% p99 latency cut, but needs fine-tuned observation model + forkable sandboxes. Track.
- **PASTE**: largest headline (43.5% task time, 1.8x tool latency) but history/pattern-dependent; reuse its non-interference + side-effect admission policy.
- Gate for all three: measure our tool-wait fraction first (S2C-2).

## Derived actionables

- S2C-1 (queue_after_gpu_queue): A/A determinism probe: VLLM_BATCH_INVARIANT=1 on MI210 vLLM with Qwen3-30B-A3B; measure tok/s tax at np=1/4/8 vs default — gfx90a officially supported; deterministic floor would tighten KLD A/A gates
- S2C-2 (measure_first): Measure tool-wait fraction on orchestrator REPL/MCP traces before any speculative-tool work — SPORK/AOSpec gains are capped by tool fraction (SPORK ≤1.18x at 5 s tools)
- S2C-3 (box_if_S2C-2_shows_>=15pct): Design note: llama.cpp slot-copy prefix fork + confidence-gated tool-name probe (SPORK D1/D2) for EPYC orchestrator — training-free; no draft model needed
- S2C-4 (note): Adopt shared-prefix-exempt rule in any KV eviction experiment; copy PREREGISTRATION.md + same-GPU pairing pattern — agent sessions share system+tool prefix

## Dive-surfaced sources (observed in fetched texts)

- http://arxiv.org/abs/2510.04371 — Speculative actions: A lossless framework for faster agentic systems (Ye et al.) → sweep3_fetch
- https://arxiv.org/abs/2506.07982 — tau2-bench (Barres et al.) → sweep3_optional
- https://arxiv.org/abs/2504.18583 — PARD: parallel draft model adaptation (ICLR 2026) → low_priority
