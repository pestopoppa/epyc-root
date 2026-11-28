# November 28 intake · recurrent state, low-bit kernels and serving

The best next kernel question raised here is how often C22 reads an identity-ordered recurrent state through a gather, and how much served time that costs. Use the existing state-copy census. The upstream 5090 single-stream results are 1.019× on 27B and 1.029× on A3B. The 1.162× row used 32 parallel sequences. Reset, rollback, replay state and nonidentity gathers need separate ownership checks before a direct view is safe.

Next, join retained 27B DF2 dispatches to the GDN implementation. The published +7.43% decode result is from RDNA4. C22 already vectorizes some routes and a common S_v=128 wave64 fallback assigns only two rows to each lane. A live, aligned scalar path with material time would justify trying the remap. The IQ2/IQ3 sign rewrite is a lower priority until eligible types are observed: C22 already computes parity in registers, and the newer upstream control erases the claimed prefill advantage.

For serving, first establish that a target workload actually loses returning turns to unified-KV pressure with a RAM prompt cache available. The A40 result is 87.0 s with the patch versus 124.6 s for baseline/eager-save off, or 95.0 s for the baseline default. W66 split-slot prefix preservation and decode-aware budgeting remain distinct experiments. NOOA’s suffix experiment saved 4–15% of **prefilled input tokens**. Cache-history replay adds a reason to check answers under reversed request order and after a cold reset.

The strongest new claims concern upstream mechanisms. This intake measured no MI210 or EPYC throughput and produced no champion KEEP. Existing N10 correctness and W66 quality work retain their priority for v11. First reuse trace files and manifests; schedule a new benchmark only if it can change a promotion decision.

## Review coverage

All 12 submitted URLs were distinct in the index. The second sweep added five sources specifying a scale contract, a model-quality protocol, two compiler lowerings and an alternative context manager. The third added two independent comparisons that change the required controls. No remaining reference justified a fourth sweep. Dives record partial read boundaries and separately identify author measurements, code checks and local transfer hypotheses. The 39 selected claims received independent source review and exact-quote replay. Tool and model assignments were independent of the worker executing the earlier brief.

## Source register

| Sweep | Source | Proposed work or monitoring condition |
|---|---|---|
| 1 | [hip: vectorize gated_delta_net state/Q/K memory accesses with coalesced float4](intake-3033.md) | GDN-VEC4-ROUTE-AUDIT |
| 1 | [hip: pure-register SWAR carry-free IQ2/IQ3 sign negation](intake-3034.md) | IQ23-SWAR-COVERAGE |
| 1 | [graph: read recurrent states in place instead of copying (#28841)](intake-3035.md) | KPF-STATE-COPY-CENSUS |
| 1 | [llama.cpp b12818 — scaled tensor support](intake-3036.md) | QUANT-SCALE-REBASE-WITNESS |
| 1 | [CUDA: one thread per row for soft_max and sum_rows on short rows](intake-3037.md) | SHORT-REDUCE-DISPATCH |
| 1 | [Inkling-2-Mini · GSQ-RCO GGUFs](intake-3038.md) | IQ23-SWAR-COVERAGE, INK2-GSQ-BASE-SCREEN |
| 1 | [GEAK v4.3.0 release](intake-3039.md) | AKX-DONOR-REOPEN, Compare deterministic cost-tier routing on verified workflow steps only when sufficient local costs exist. |
| 1 | [TileLang v0.1.16](intake-3040.md) | AKX-WAVE64-REDUCE-CODEGEN, Qualify an OpenMP grid for a real CPU compute/prefill tile with independent iterations. |
| 1 | [Letting Models Manage Their Own Context: Where We Stand](intake-3041.md) | CTX-ARCHIVE-ROUNDTRIP, Keep approximate suffix-cache reuse separate from exact prefix hits. |
| 1 | [LLM Agent Authorization Across Context Compaction](intake-3042.md) | HR-COMPACTION-AUTHORITY |
| 1 | [Stable Gated DeltaNet-2: Understanding and Mitigating Recurrent State Instability](intake-3043.md) | Recognize the operator/state requirements of a future Stable GDN-2 checkpoint. |
| 1 | [server: save idle slots before purge and retry failed prompt cache restores](intake-3044.md) | KPF-PRESSURE-RESTORE-REPLAY |
| 2 | [ggml: support quant scales for fp8 and nvfp4](intake-3045.md) | QUANT-SCALE-REBASE-WITNESS |
| 2 | [GSQ-RCO model evaluation](intake-3046.md) | INK2-GSQ-BASE-SCREEN |
| 2 | [[ROCm] Skip the reduce workspace when all reducing threads share a wavefront](intake-3047.md) | AKX-WAVE64-REDUCE-CODEGEN |
| 2 | [[CPU] Support OpenMP parallel of grid loops](intake-3048.md) | Qualify an OpenMP grid for a real CPU compute/prefill tile with independent iterations. |
| 2 | [SideQuest: Model-Driven KV Cache Management for Long-Horizon Agentic Reasoning](intake-3049.md) | CTX-ARCHIVE-ROUNDTRIP, Keep approximate suffix-cache reuse separate from exact prefix hits. |
| 3 | [Request Order Matters: Cache-History Sensitivity in Selective KV-Cache Reuse for Rolling Agents](intake-3050.md) | Keep approximate suffix-cache reuse separate from exact prefix hits. |
| 3 | [Inkling 2 Mini in 8 GB and Hy4 Flash GGUFs](intake-3051.md) | INK2-GSQ-BASE-SCREEN |

[Stage 3 proposal and full recommendation mapping](stage3-plan.md)

## Stage 4 filing

The operator approved the November 28 plan. Eight existing handoffs now carry ten new offline task briefs, the extended recurrent-state copy census and four monitor conditions. The orchestration work covers context recovery and authorization after compaction. AutoKernel owns candidate reuse and the conditional cost-tier routing comparison. The existing W66 and N10 owners retain their running work. [Approved plan and owner mappings](stage3-plan.md)
