# November 28 intake · proposed filing for review

The existing recurrent-state census is the first kernel follow-up. Score eligible copy cost on C22 before considering a port of #30139. Next use retained DF2 traces to check whether #33208 reaches an exposed scalar path on gfx90a. For serving, investigate #33177 only for a workload with unified KV, a RAM prompt cache and failed restores under pressure. These screens can run alongside the existing N10 numerical gate and W66 quality work. Neither new code nor a default belongs on the v11 fold list from source evidence alone.

## Work in priority order

1. **Pre-v11 kernel decisions.** P1 extends an existing state-copy census. P2 checks eligible GDN dispatches. P3 and P5 are cheaper screens if matching tensor types or reductions already appear in retained traces. The C22 candidate, graph hashes and numerical gates are the common inputs; each screen has an independent stopping point.
2. **Pre-v11 serving decision.** P15 checks whether the pressure-recovery change can help a real server configuration. Inspect configuration and restore logs first. Leave W66 quality and accepted-work testing with their current owners.
3. **Model formats and compiler work.** P4 and P6 preserve compatibility and quality controls for a rebase or mixed-quant model. P7 and P9 cover candidate replay and wave64 code generation; M8 and M10 wait for local costs or an eligible CPU tile. Keep these in the next campaign unless an actual promotion dependency appears.
4. **Agent context and future recurrent architectures.** P11 and P13 share archived session inputs. P13’s provenance check precedes live activation of compaction. Approximate suffix repair (M12) and Stable GDN-2 (M14) have distinct triggers. None is a prerequisite to v11 kernel selection.

## Proposed owner edits

| Packet | Task or monitor | Owner |
|---|---|---|
| P1 | KPF-STATE-COPY-CENSUS | kv-cache-program |
| P2 | GDN-VEC4-ROUTE-AUDIT | autokernel-loop |
| P3 | IQ23-SWAR-COVERAGE | quantization-and-low-bit |
| P4 | QUANT-SCALE-REBASE-WITNESS | kernel-champion-and-promotion |
| P5 | SHORT-REDUCE-DISPATCH | autokernel-loop |
| P6 | INK2-GSQ-BASE-SCREEN | model-evaluation-queue |
| P7 | AKX-DONOR-REOPEN | autokernel-akx-program |
| M8 | Compare deterministic cost-tier routing on verified workflow steps only when sufficient local costs exist. | autokernel-akx-program |
| P9 | AKX-WAVE64-REDUCE-CODEGEN | autokernel-akx-program |
| M10 | Qualify an OpenMP grid for a real CPU compute/prefill tile with independent iterations. | autokernel-akx-program |
| P11 | CTX-ARCHIVE-ROUNDTRIP | context-and-token-economy |
| M12 | Keep approximate suffix-cache reuse separate from exact prefix hits. | kv-cache-program |
| P13 | HR-COMPACTION-AUTHORITY | harness-program |
| M14 | Recognize the operator/state requirements of a future Stable GDN-2 checkpoint. | autokernel-loop |
| P15 | KPF-PRESSURE-RESTORE-REPLAY | kv-cache-program |

## Measurement and filing contract

The source-first scan covered the nominated patches, primary evidence, retained owner records and the pinned local implementation references below. Local dispatch exposure, quality equivalence and served improvements are open empirical questions. This plan adds ten non-inference screens, extends one existing brief and records four monitoring conditions. Ten distinct boxes preserve the operator, kernel, compiler and harness decisions inside the four work groups above. No new handoff, shared service, production build or index row is needed.

For each screen freeze input and code hashes, content-verify the incumbent and loaded library, declare the minimum useful effect and sample-size error before scoring. Use per-item receipts, a request/session-disjoint holdout or later window, and all missing, failed, invalid or abstained cases in the denominator. Record zero eligible cases as an outcome. Apply A/A noise, predetermined stopping rules and the existing numerical, safety and served-performance margins before any escalation. Formal interim looks are futility-only. A static source or ISA count cannot establish served throughput. Use independent CPU/HIP references where applicable. Any later live run requires owner booking. Unrelated screens can proceed independently; coordinate writes to the same owner.

At approved filing, add each new box and its implementation/acceptance brief to the named track backlog. Add monitor prose under its owner without a dispatchable box. Preserve the existing handoff index next actions: current work has priority. Reconcile ownership and regenerate indices for changed handoffs using the standard workflow.

### P1 · KPF-STATE-COPY-CENSUS

Quantify the remaining recurrent read-copy time after the snapshot write optimization. C22 invokes the main gather. Its write-side snapshot optimization answers a different question. The existing census already owns rollback, slot reuse and phase transitions.

Extend the existing census with an eligibility column for the upstream read-side cache-row view; annotate each retained CPU/HIP dispatch with gather bytes, time, dtype and alias/ownership exclusions.

Freeze the 27B/A3B request traces, graph and store hashes. Split by request, retain a later window and report eligible/total, missing/inconclusive and bytes/time per forward. Baseline is the actual C22 gather. Keep full preallocation, reset/zeroing, nonidentity, extra state, custom/BF16 conversion, rollback snapshots and packed replay inputs separate. For a surviving candidate compare recurrent/conv and output hashes after reset, reuse, replay and rollback, plus non-fused chunk ordering and real wall time. Stop if eligible cost cannot clear the existing serving noise floor.

Owner: [kv-cache-program](../../../handoffs/active/kv-cache-program.md), track `kv-prefix-fork-and-paged-attention`. Inspected implementation: Root 1f30474ac. llama.cpp b1e1864cb src/llama-graph.cpp::build_rs, src/models/delta-net-base.cpp; root handoff KPF-STATE-COPY-CENSUS. Evidence: [intake-3035#record](intake-3035.md).

Domain index: routing-and-optimization-index.md. Retain the current owning row and its queue order.

Keep the existing task and its done-when. Append the read-side eligibility fields, exclusions and timing decision to its worker brief.

### P2 · GDN-VEC4-ROUTE-AUDIT

Decide whether any served C22 GDN route still pays for scalar state or Q/K loads. The native wave64 S_v128 fallback has two rows per lane. Several served rows/fused variants already vectorize. A literal upstream guard can be dead code.

Join retained DF2 verify and decode dispatches to the C22 GDN code objects and bound the time in eligible scalar loads before considering a remap.

Record wave width, lanes per column, rows per lane, aligned base/stride/offset for state and Q/K, KDA, K=1 vs K>1 and replay snapshots. Freeze all observed symbols and a held-out request window, including zero hits. Compare existing scalar, vector and scalar-load/quad-mapped paths. ISA dwordx4 proves width, not transaction coalescing; require memory counters, per-state parity and the existing deterministic/KLD checks before any isolated candidate can advance to a served comparison.

Owner: [autokernel-loop](../../../handoffs/active/autokernel-loop.md), track `autokernel-research-loop`. Inspected implementation: Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/gated_delta_net.cu::gdn_fused_try; GDN-FUSED-SERVED-GATE and NP2 closed. Evidence: [intake-3033#record](intake-3033.md).

Domain index: inference-research-index.md. Retain the current owning row and its queue order.

Proposed box and brief (inputs point to the preserved source review):

```text
- [ ] **GDN-VEC4-ROUTE-AUDIT** [non-inference] Join retained DF2 verify and decode dispatches to the C22 GDN code objects and bound the time in eligible scalar loads before considering a remap.
      · done when: GDN-VEC4-ROUTE-AUDIT.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition under the acceptance conditions above.
      · gate: none
      · inputs: research/deep-dives/intake-nov28-gdn-serving/intake-3033.md
```

Brief location: Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/gated_delta_net.cu::gdn_fused_try; GDN-FUSED-SERVED-GATE and NP2 closed. Approach: Join retained DF2 verify and decode dispatches to the C22 GDN code objects and bound the time in eligible scalar loads before considering a remap. Acceptance: inspect GDN-VEC4-ROUTE-AUDIT.json against the controls above.

### P3 · IQ23-SWAR-COVERAGE

Identify real nonzero IQ2/IQ3 decode work that can benefit from carry-free sign negation. Parity is already register-based. IQ4 codebooks, Zero/−128, and IQ1_S layers in the IQ3_S artifact cannot silently inherit the proof.

Classify live IQ2/IQ3 MMVQ and MMQ shapes and exhaustively compare the candidate byte-negation against their current signed decode before choosing a kernel variant.

Use the pinned tables and tensor manifests; hold out model/shape families. Save type/sign/code pairs and all mismatches, excluded types, row hits and static/dynamic instruction counts including spills. Baseline is existing popcount plus vector compare/subtract. Stage served work only if exact for all applicable pairs and measured decode time can beat A/A variation. For Zen 5 compare native lane masks and widening only on an actual CPU bottleneck.

Owner: [quantization-and-low-bit](../../../handoffs/active/quantization-and-low-bit.md), track `iqk-iquant-enablement`. Inspected implementation: Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/vecdotq.cuh::unpack_ksigns; IQ4-PERM-PLACEMENT; Inkling per-tensor type inventory. Evidence: [intake-3034#record](intake-3034.md), [intake-3038#record](intake-3038.md).

Domain index: inference-research-index.md. Retain the current owning row and its queue order.

Proposed box and brief (inputs point to the preserved source review):

```text
- [ ] **IQ23-SWAR-COVERAGE** [non-inference] Classify live IQ2/IQ3 MMVQ and MMQ shapes and exhaustively compare the candidate byte-negation against their current signed decode before choosing a kernel variant.
      · done when: IQ23-SWAR-COVERAGE.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition under the acceptance conditions above.
      · gate: none
      · inputs: research/deep-dives/intake-nov28-gdn-serving/intake-3034.md
```

Brief location: Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/vecdotq.cuh::unpack_ksigns; IQ4-PERM-PLACEMENT; Inkling per-tensor type inventory. Approach: Classify live IQ2/IQ3 MMVQ and MMQ shapes and exhaustively compare the candidate byte-negation against their current signed decode before choosing a kernel variant. Acceptance: inspect IQ23-SWAR-COVERAGE.json against the controls above.

### P4 · QUANT-SCALE-REBASE-WITNESS

Protect scale-axis semantics at the next ggml rebase or model import. The fork has prior narrow NVFP4 overlap. Scale sidecars, graph builder, M(O)E indexing, CPU repack and backend rejection all affect correctness.

Build a pinned rebase fixture manifest for scalar, channel, expert and channel-by-expert scales with positive and negative CPU reference outputs.

Use independent dense/routed microtensors and deliberately distinct per-axis scales, absent/wrong shape and F32-type negatives. Check views, split weights, LoRA and fallback declarations including the MoE cache. Preserve raw outputs and precise placement/refusal for all cases, hold out an expert permutation. Require agreement vs explicit F32 epilogue and no silent CPU fallback before a HIP compatibility run. Compare HBM/DDR bytes and conversion cost only when actual scaled models require it.

Owner: [kernel-champion-and-promotion](../../../handoffs/active/kernel-champion-and-promotion.md), track `autokernel-champion-aggregate`. Inspected implementation: Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml.c, src/llama-graph.cpp; root FOLD-CENSUS-1; b12818 ggml_mul_mat and ggml_mul_mat_id. Evidence: [intake-3036#record](intake-3036.md), [intake-3045#record](intake-3045.md).

Domain index: inference-research-index.md. Retain the current owning row and its queue order.

Proposed box and brief (inputs point to the preserved source review):

```text
- [ ] **QUANT-SCALE-REBASE-WITNESS** [non-inference] Build a pinned rebase fixture manifest for scalar, channel, expert and channel-by-expert scales with positive and negative CPU reference outputs.
      · done when: QUANT-SCALE-REBASE-WITNESS.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition under the acceptance conditions above.
      · gate: none
      · inputs: research/deep-dives/intake-nov28-gdn-serving/intake-3036.md
```

Brief location: Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml.c, src/llama-graph.cpp; root FOLD-CENSUS-1; b12818 ggml_mul_mat and ggml_mul_mat_id. Approach: Build a pinned rebase fixture manifest for scalar, channel, expert and channel-by-expert scales with positive and negative CPU reference outputs. Acceptance: inspect QUANT-SCALE-REBASE-WITNESS.json against the controls above.

### P5 · SHORT-REDUCE-DISPATCH

Measure whether one thread per short row addresses material local reduction time. The earlier census was about weight matmuls. SUM_ROWS has a separate backend entry path. Local incidence of tiny reduction rows is unknown.

Count SOFT_MAX and SUM_ROWS ncols≤8 in retained served GPU traces, with shape, dispatch entry, summed kernel time and a full-request upper bound.

Freeze eligible workloads and hold out later traces. Retain zeros, missing shapes, partial joins, row strides, masks and tail widths. Compare current block/row to one thread/row only for a material bin; test 1–8 and adjacent widths, FP32 reference, noncontiguous/masked cases. AMD wave64 and CPU SIMD across rows have distinct thresholds. Stop on negligible recoverable wall time.

Owner: [autokernel-loop](../../../handoffs/active/autokernel-loop.md), track `autokernel-research-loop`. Inspected implementation: Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/sumrows.cu::ggml_cuda_op_sum_rows, softmax.cu; AK-SHORT-ROW-CENSUS. Evidence: [intake-3037#record](intake-3037.md).

Domain index: inference-research-index.md. Retain the current owning row and its queue order.

Proposed box and brief (inputs point to the preserved source review):

```text
- [ ] **SHORT-REDUCE-DISPATCH** [non-inference] Count SOFT_MAX and SUM_ROWS ncols≤8 in retained served GPU traces, with shape, dispatch entry, summed kernel time and a full-request upper bound.
      · done when: SHORT-REDUCE-DISPATCH.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition under the acceptance conditions above.
      · gate: none
      · inputs: research/deep-dives/intake-nov28-gdn-serving/intake-3037.md
```

Brief location: Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/sumrows.cu::ggml_cuda_op_sum_rows, softmax.cu; AK-SHORT-ROW-CENSUS. Approach: Count SOFT_MAX and SUM_ROWS ncols≤8 in retained served GPU traces, with shape, dispatch entry, summed kernel time and a full-request upper bound. Acceptance: inspect SHORT-REDUCE-DISPATCH.json against the controls above.

### P6 · INK2-GSQ-BASE-SCREEN

Determine whether publisher-mixed GGUFs deserve a separate Base evaluation arm. The existing paired Inkblot attribution requires the same quant on both sides. A GSQ-RCO Base arm answers a different quality/placement question. A Base model can contain unsupported IQ1_S/Q2_0 tensors despite its headline type.

Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked.

Control against same Base checkpoint, same passes, tokenizer/template, sampling, native runtime, quantization and expert placement identified per tensor. Compare candidate allocation at matched bytes using held-out prompts, pre-sampler KLD/same-top and independent graded outputs; separate parse failures, caps, timeouts and fallback. Do not replace the matched Base/Inkblot pair. Retain raw outputs, draft vs non-draft and host embedding/KV/scratch costs. No source-reported task average counts as a local result.

Owner: [model-evaluation-queue](../../../handoffs/active/model-evaluation-queue.md), track `model-evaluation-queue`. Inspected implementation: Root 1f30474ac. INK2-MEAS-2, INK2-INKBLOT-ART/PAIR/SLOTS, INK2-MI210-PLACE-1 in model-evaluation-queue.md. Evidence: [intake-3038#record](intake-3038.md), [intake-3046#record](intake-3046.md), [intake-3051#record](intake-3051.md).

Domain index: research-evaluation-index.md. Retain the current owning row and its queue order.

Proposed box and brief (inputs point to the preserved source review):

```text
- [ ] **INK2-GSQ-BASE-SCREEN** [non-inference] Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked.
      · done when: INK2-GSQ-BASE-SCREEN.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition under the acceptance conditions above.
      · gate: none
      · inputs: research/deep-dives/intake-nov28-gdn-serving/intake-3038.md
```

Brief location: Root 1f30474ac. INK2-MEAS-2, INK2-INKBLOT-ART/PAIR/SLOTS, INK2-MI210-PLACE-1 in model-evaluation-queue.md. Approach: Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked. Acceptance: inspect INK2-GSQ-BASE-SCREEN.json against the controls above.

### P7 · AKX-DONOR-REOPEN

Prove retained kernel patches can serve as verified donors after workspace cleanup. Retention and Pareto ranking exist; a reproducible donor/founder/incumbent replay under the existing gate is the distinct operational question.

Replay archived donor and parent identities after workspace removal and bind reconstructed patch bytes to the existing verifier and promotion receipts.

Pin successful, failed, retained-only, missing and changed-digest fixtures with a later archive record. Check all requested donors, exact bytes, acceptance, independent resource/numerical guards and explicit abstentions. Accept only if valid records reconstruct and invalid cases cannot promote. No search budget or multi-GPU deployment implied.

Owner: [autokernel-akx-program](../../../handoffs/active/autokernel-akx-program.md), track `autokernel-cross-workload-keep-gate`. Inspected implementation: Root 1f30474ac. AKX-PARETO-RETAIN, AK-WM-3 and the immutable source-candidate archive in autokernel-loop.md. Evidence: [intake-3039#record](intake-3039.md).

Domain index: inference-research-index.md. Retain the current owning row and its queue order.

Proposed box and brief (inputs point to the preserved source review):

```text
- [ ] **AKX-DONOR-REOPEN** [non-inference] Replay archived donor and parent identities after workspace removal and bind reconstructed patch bytes to the existing verifier and promotion receipts.
      · done when: AKX-DONOR-REOPEN.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition under the acceptance conditions above.
      · gate: none
      · inputs: research/deep-dives/intake-nov28-gdn-serving/intake-3039.md
```

Brief location: Root 1f30474ac. AKX-PARETO-RETAIN, AK-WM-3 and the immutable source-candidate archive in autokernel-loop.md. Approach: Replay archived donor and parent identities after workspace removal and bind reconstructed patch bytes to the existing verifier and promotion receipts. Acceptance: inspect AKX-DONOR-REOPEN.json against the controls above.

### M8 · Compare deterministic cost-tier routing on verified workflow steps only when sufficient local costs exist.

Compare deterministic cost-tier routing on verified workflow steps only when sufficient local costs exist. The release supplies a control design and no isolated routing uplift; a pooled MI300X workflow comparison is a different endpoint.

When phase-labeled cost, verifier and fallback receipts exist for multiple worker tiers, replay a fixed routing map on a later batch at equal verification quality.

Track all attempted steps, one fallback, model/turn cost and verified completions. Keep single-GPU fusion search separate from the eight-device example. No routing change until the replay demonstrates lower total cost at equal accepted outcomes.

Owner: [autokernel-akx-program](../../../handoffs/active/autokernel-akx-program.md), track `autokernel-cross-workload-keep-gate`. Inspected implementation: Root 1f30474ac. AKX routing and GEAK e2e_workflow/routing/tier_map.js @ b22cf523. Evidence: [intake-3039#record](intake-3039.md).

Domain index: inference-research-index.md. Retain the current owning row and its queue order.

File the trigger as owner prose. It opens an evaluation only after the condition above is observed.

### P9 · AKX-WAVE64-REDUCE-CODEGEN

Test a concrete gfx90a compiler backend improvement without conflating it with ROCm 10 or WMMA. The earlier MI210 build required compatibility shims. The upstream author checked MI250X at 6.2.4 on an earlier commit; the current local 6.2 build and hot-path eligibility remain open.

Compare retained MI210 TileLang build failures and archived reduction code with the tagged single-wave workspace predicate, recording exact compatibility requirements before any native trial.

Freeze one-wave and cross-wave reference reductions, targets 32 and 64, compiler and flags. Preserve rejected builds, emitted LDS/barriers and PyTorch scalar reference across sizes. Use an unchanged multi-wave case and held-out tail. A later isolated build must prove the same live operator saves time; four-to-two barriers alone never constitutes a speed result.

Owner: [autokernel-akx-program](../../../handoffs/active/autokernel-akx-program.md), track `autokernel-all-devices-all-dimensions`. Inspected implementation: Root 1f30474ac. AKX-ALL-28 v0.1.15 compile record and TileLang #3959 reduce.cc. Evidence: [intake-3040#record](intake-3040.md), [intake-3047#record](intake-3047.md).

Domain index: inference-research-index.md. Retain the current owning row and its queue order.

Proposed box and brief (inputs point to the preserved source review):

```text
- [ ] **AKX-WAVE64-REDUCE-CODEGEN** [non-inference] Compare retained MI210 TileLang build failures and archived reduction code with the tagged single-wave workspace predicate, recording exact compatibility requirements before any native trial.
      · done when: AKX-WAVE64-REDUCE-CODEGEN.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition under the acceptance conditions above.
      · gate: none
      · inputs: research/deep-dives/intake-nov28-gdn-serving/intake-3040.md
```

Brief location: Root 1f30474ac. AKX-ALL-28 v0.1.15 compile record and TileLang #3959 reduce.cc. Approach: Compare retained MI210 TileLang build failures and archived reduction code with the tagged single-wave workspace predicate, recording exact compatibility requirements before any native trial. Acceptance: inspect AKX-WAVE64-REDUCE-CODEGEN.json against the controls above.

### M10 · Qualify an OpenMP grid for a real CPU compute/prefill tile with independent iterations.

Qualify an OpenMP grid for a real CPU compute/prefill tile with independent iterations. The pass defaults off. Serial fallback for overlapping writes, opaque calls or tiny grids can erase a headline assumption. No Zen 5 timings exist in these sources.

When a CPU tile with provably independent outputs and material incumbent time appears, compare identical serial and grid-parallel builds under matched optimization and NPS4 placement.

Use actual C/LLVM backend, thread cap, OMP placement, grid trip threshold, negative alias case, one-thread baseline and held-out tail sizes. Price OpenMP runtime and nested parallelism. No extrapolation to bandwidth-bound decode.

Owner: [autokernel-akx-program](../../../handoffs/active/autokernel-akx-program.md), track `autokernel-all-devices-all-dimensions`. Inspected implementation: Root 1f30474ac. TileLang #3109 materialize_cpu_parallel_grid and C/LLVM lowerers; AKX CPU path. Evidence: [intake-3040#record](intake-3040.md), [intake-3048#record](intake-3048.md).

Domain index: inference-research-index.md. Retain the current owning row and its queue order.

File the trigger as owner prose. It opens an evaluation only after the condition above is observed.

### P11 · CTX-ARCHIVE-ROUNDTRIP

Make a bounded comparison between model-selected and harness-selected compaction on real agent histories. The current index-summary flow and W66 stable-prefix preservation do not measure replacing a selected event range and retrieving original evidence under a fixed token budget.

Replay range collapse and tagged original-event retrieval against the incumbent compactor on frozen tool-use histories, measuring evidence recovery, task correctness and total tokens.

Use immutable same-input histories, held-out sessions, 80%-style matched-budget baseline plus no-collapse where feasible. Exercise overlap, nesting, repeated range, missing IDs and abstention. Maintain format and tool-state checks, successful artifacts, all invalid/censored/failed runs, compactor compute and model call count; early failure cannot count as savings. Bind authorization separately before live activation.

Owner: [context-and-token-economy](../../../handoffs/active/context-and-token-economy.md), track `delegation-context-preassembly`. Inspected implementation: Root 1f30474ac. epyc-orchestrator 59a1d469 src/graph/compaction.py::_maybe_compact_context; existing NOOA record and pinned EventManager.collapse. Evidence: [intake-3041#record](intake-3041.md), [intake-3049#record](intake-3049.md).

Domain index: routing-and-optimization-index.md. Retain the current owning row and its queue order.

Proposed box and brief (inputs point to the preserved source review):

```text
- [ ] **CTX-ARCHIVE-ROUNDTRIP** [non-inference] Replay range collapse and tagged original-event retrieval against the incumbent compactor on frozen tool-use histories, measuring evidence recovery, task correctness and total tokens.
      · done when: CTX-ARCHIVE-ROUNDTRIP.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition under the acceptance conditions above.
      · gate: none
      · inputs: research/deep-dives/intake-nov28-gdn-serving/intake-3041.md
```

Brief location: Root 1f30474ac. epyc-orchestrator 59a1d469 src/graph/compaction.py::_maybe_compact_context; existing NOOA record and pinned EventManager.collapse. Approach: Replay range collapse and tagged original-event retrieval against the incumbent compactor on frozen tool-use histories, measuring evidence recovery, task correctness and total tokens. Acceptance: inspect CTX-ARCHIVE-ROUNDTRIP.json against the controls above.

### M12 · Keep approximate suffix-cache reuse separate from exact prefix hits.

Keep approximate suffix-cache reuse separate from exact prefix hits. After a mid-history edit the retained suffix tokens may be equal while their contextual K/V no longer is. W66 did not exercise this mechanism.

When observed edits leave a material reusable suffix, compare full recompute, exact prefix-only reuse and approximate selective suffix repair before proposing local activation.

Freeze reversed request order and edit location, stale dependent facts, suffix lengths, matched backend, and cold-cache controls. Save per-token divergence, task acceptance, TTFT, joint wall and recomputed tokens on held-out histories. Count invalid/missing/aborted outputs. Advance only with an authorized fidelity margin and attributable wall savings.

Owner: [kv-cache-program](../../../handoffs/active/kv-cache-program.md), track `kv-prefix-fork-and-paged-attention`. Inspected implementation: Root 1f30474ac. W66 prefix evidence and C22 prompt restore; SGLang Qwen3.6-27B approximate suffix experiment. Evidence: [intake-3041#record](intake-3041.md), [intake-3049#record](intake-3049.md), [intake-3050#record](intake-3050.md).

Domain index: routing-and-optimization-index.md. Retain the current owning row and its queue order.

File the trigger as owner prose. It opens an evaluation only after the condition above is observed.

### P13 · HR-COMPACTION-AUTHORITY

Verify authorization always consults the trusted ordered user-turn record across compaction. The local compactor produces model-facing derived text. Its existence establishes neither a vulnerability nor a guarantee about authorization input. Direct policy, persisted resume and delegated tools are distinct consumers.

Trace trusted user turns from ingress to approval after compaction and resume, then exercise inert fixtures for exact content, order, provenance and completeness.

Use a frozen benign action/permission matrix with a trusted original projection and unmodified baseline. Cover missing, duplicated and reordered entries, derived summaries and delegated records without executing external actions. Compare every allow/deny/abstain and record failures; hold out resume sessions. If all consumers already enforce the contract, cite the binding tests and close. Otherwise repair the narrowest trust-boundary consumer before any live activation.

Owner: [harness-program](../../../handoffs/active/harness-program.md), track `harness-selection-and-integration`. Inspected implementation: Root 1f30474ac. epyc-orchestrator 59a1d469 src/graph/compaction.py, src/graph/approval_gate.py, src/tool_policy.py and their tests. Evidence: [intake-3042#record](intake-3042.md).

Domain index: inference-research-index.md, user-facing-harness-index.md. Retain the current owning row and its queue order.

Proposed box and brief (inputs point to the preserved source review):

```text
- [ ] **HR-COMPACTION-AUTHORITY** [non-inference] Trace trusted user turns from ingress to approval after compaction and resume, then exercise inert fixtures for exact content, order, provenance and completeness.
      · done when: HR-COMPACTION-AUTHORITY.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition under the acceptance conditions above.
      · gate: none
      · inputs: research/deep-dives/intake-nov28-gdn-serving/intake-3042.md
```

Brief location: Root 1f30474ac. epyc-orchestrator 59a1d469 src/graph/compaction.py, src/graph/approval_gate.py, src/tool_policy.py and their tests. Approach: Trace trusted user turns from ingress to approval after compaction and resume, then exercise inert fixtures for exact content, order, provenance and completeness. Acceptance: inspect HR-COMPACTION-AUTHORITY.json against the controls above.

### M14 · Recognize the operator/state requirements of a future Stable GDN-2 checkpoint.

Recognize the operator/state requirements of a future Stable GDN-2 checkpoint. The new erase/write equations require compatible trained weights. State growth is a mathematical/training result, not measured local inference instability.

On a compatible trained checkpoint or an observed state-growth failure, record state norm and logits by context length, precision and reset/replay mode before selecting fused or chunkwise kernels.

Use the same weights and token stream, normalize state and output comparisons, and distinguish recurrent, hybrid and compute precision. CPU and GPU can both run a diagnostic reference; published RULER numbers do not select a local kernel.

Owner: [autokernel-loop](../../../handoffs/active/autokernel-loop.md), track `autokernel-research-loop`. Inspected implementation: Root 1f30474ac. GDN-FUSED-VARIANT, KPF-STATE-COPY-CENSUS; recurrent vs hybrid SSM state. Evidence: [intake-3043#record](intake-3043.md).

Domain index: inference-research-index.md. Retain the current owning row and its queue order.

File the trigger as owner prose. It opens an evaluation only after the condition above is observed.

### P15 · KPF-PRESSURE-RESTORE-REPLAY

Separate RAM-cache restore failures under pressure from template-prefix changes. Returning-turn TTFT depends on the eager idle pass, RAM cache, eligible unified capacity and target survival. W66 used split slots, with a different symptom.

Replay recorded return-turn timelines under identical unified KV and RAM limits, distinguishing save-before-purge, candidate replacement and bounded restore retry.

Pin return episodes, idle policy, cache identity and source/store. Compare baseline pass-on, baseline pass-off and candidate pass-off; add candidate pass-on if testing production interaction. Keep cache-disabled and split-slot controls. Hold out a later pressure trace. Record every attempted save/restore/retry, bytes, blocked tick, misses, p50 TTFT/p99 visible gap, full recomputes and total wall. Stop for no eligible failed restores or if transfer stalls erase the gain.

Owner: [kv-cache-program](../../../handoffs/active/kv-cache-program.md), track `kv-unified-stack-rollout`. Inspected implementation: Root 1f30474ac. epyc-llama C22 tools/server/server-context.cpp::select_slot and cache_idle_slots handling; kv-cache-program KVU-16; prior idle-save stall intake-2809. Evidence: [intake-3044#record](intake-3044.md).

Domain index: routing-and-optimization-index.md. Retain the current owning row and its queue order.

Proposed box and brief (inputs point to the preserved source review):

```text
- [ ] **KPF-PRESSURE-RESTORE-REPLAY** [non-inference] Replay recorded return-turn timelines under identical unified KV and RAM limits, distinguishing save-before-purge, candidate replacement and bounded restore retry.
      · done when: KPF-PRESSURE-RESTORE-REPLAY.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition under the acceptance conditions above.
      · gate: none
      · inputs: research/deep-dives/intake-nov28-gdn-serving/intake-3044.md
```

Brief location: Root 1f30474ac. epyc-llama C22 tools/server/server-context.cpp::select_slot and cache_idle_slots handling; kv-cache-program KVU-16; prior idle-save stall intake-2809. Approach: Replay recorded return-turn timelines under identical unified KV and RAM limits, distinguishing save-before-purge, candidate replacement and bounded restore retry. Acceptance: inspect KPF-PRESSURE-RESTORE-REPLAY.json against the controls above.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| RI-NOV28-1 | intake-3035#record | Extend the existing census with an eligibility column for the upstream read-side cache-row view; annotate each retained CPU/HIP dispatch with gather bytes, time, dtype and alias/ownership exclusions. | P1 / KPF-STATE-COPY-CENSUS |
| RI-NOV28-2 | intake-3033#record | Join retained DF2 verify and decode dispatches to the C22 GDN code objects and bound the time in eligible scalar loads before considering a remap. | P2 / GDN-VEC4-ROUTE-AUDIT |
| RI-NOV28-3 | intake-3034#record | Classify live IQ2/IQ3 MMVQ and MMQ shapes and exhaustively compare the candidate byte-negation against their current signed decode before choosing a kernel variant. | P3 / IQ23-SWAR-COVERAGE |
| RI-NOV28-4 | intake-3036#record | Build a pinned rebase fixture manifest for scalar, channel, expert and channel-by-expert scales with positive and negative CPU reference outputs. | P4 / QUANT-SCALE-REBASE-WITNESS |
| RI-NOV28-5 | intake-3037#record | Count SOFT_MAX and SUM_ROWS ncols≤8 in retained served GPU traces, with shape, dispatch entry, summed kernel time and a full-request upper bound. | P5 / SHORT-REDUCE-DISPATCH |
| RI-NOV28-6 | intake-3038#record | Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked. | P6 / INK2-GSQ-BASE-SCREEN |
| RI-NOV28-7 | intake-3039#record | Replay archived donor and parent identities after workspace removal and bind reconstructed patch bytes to the existing verifier and promotion receipts. | P7 / AKX-DONOR-REOPEN |
| RI-NOV28-8 | intake-3039#record | When phase-labeled cost, verifier and fallback receipts exist for multiple worker tiers, replay a fixed routing map on a later batch at equal verification quality. | M8 |
| RI-NOV28-9 | intake-3040#record | Compare retained MI210 TileLang build failures and archived reduction code with the tagged single-wave workspace predicate, recording exact compatibility requirements before any native trial. | P9 / AKX-WAVE64-REDUCE-CODEGEN |
| RI-NOV28-10 | intake-3040#record | When a CPU tile with provably independent outputs and material incumbent time appears, compare identical serial and grid-parallel builds under matched optimization and NPS4 placement. | M10 |
| RI-NOV28-11 | intake-3041#record | Replay range collapse and tagged original-event retrieval against the incumbent compactor on frozen tool-use histories, measuring evidence recovery, task correctness and total tokens. | P11 / CTX-ARCHIVE-ROUNDTRIP |
| RI-NOV28-12 | intake-3041#record | When observed edits leave a material reusable suffix, compare full recompute, exact prefix-only reuse and approximate selective suffix repair before proposing local activation. | M12 |
| RI-NOV28-13 | intake-3042#record | Trace trusted user turns from ingress to approval after compaction and resume, then exercise inert fixtures for exact content, order, provenance and completeness. | P13 / HR-COMPACTION-AUTHORITY |
| RI-NOV28-14 | intake-3043#record | On a compatible trained checkpoint or an observed state-growth failure, record state norm and logits by context length, precision and reset/replay mode before selecting fused or chunkwise kernels. | M14 |
| RI-NOV28-15 | intake-3044#record | Replay recorded return-turn timelines under identical unified KV and RAM limits, distinguishing save-before-purge, candidate replacement and bounded restore retry. | P15 / KPF-PRESSURE-RESTORE-REPLAY |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-3033",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-loop.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Join retained DF2 verify and decode dispatches to the C22 GDN code objects and bound the time in eligible scalar loads before considering a remap."
      ]
    },
    {
      "id": "intake-3034",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Classify live IQ2/IQ3 MMVQ and MMQ shapes and exhaustively compare the candidate byte-negation against their current signed decode before choosing a kernel variant."
      ]
    },
    {
      "id": "intake-3035",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Extend the existing census with an eligibility column for the upstream read-side cache-row view; annotate each retained CPU/HIP dispatch with gather bytes, time, dtype and alias/ownership exclusions."
      ]
    },
    {
      "id": "intake-3036",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Build a pinned rebase fixture manifest for scalar, channel, expert and channel-by-expert scales with positive and negative CPU reference outputs."
      ]
    },
    {
      "id": "intake-3037",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-loop.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Count SOFT_MAX and SUM_ROWS ncols≤8 in retained served GPU traces, with shape, dispatch entry, summed kernel time and a full-request upper bound."
      ]
    },
    {
      "id": "intake-3038",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md",
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Classify live IQ2/IQ3 MMVQ and MMQ shapes and exhaustively compare the candidate byte-negation against their current signed decode before choosing a kernel variant.",
        "Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked."
      ]
    },
    {
      "id": "intake-3039",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Replay archived donor and parent identities after workspace removal and bind reconstructed patch bytes to the existing verifier and promotion receipts.",
        "When phase-labeled cost, verifier and fallback receipts exist for multiple worker tiers, replay a fixed routing map on a later batch at equal verification quality."
      ]
    },
    {
      "id": "intake-3040",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Compare retained MI210 TileLang build failures and archived reduction code with the tagged single-wave workspace predicate, recording exact compatibility requirements before any native trial.",
        "When a CPU tile with provably independent outputs and material incumbent time appears, compare identical serial and grid-parallel builds under matched optimization and NPS4 placement."
      ]
    },
    {
      "id": "intake-3041",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/context-and-token-economy.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Replay range collapse and tagged original-event retrieval against the incumbent compactor on frozen tool-use histories, measuring evidence recovery, task correctness and total tokens.",
        "When observed edits leave a material reusable suffix, compare full recompute, exact prefix-only reuse and approximate selective suffix repair before proposing local activation."
      ]
    },
    {
      "id": "intake-3042",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Trace trusted user turns from ingress to approval after compaction and resume, then exercise inert fixtures for exact content, order, provenance and completeness."
      ]
    },
    {
      "id": "intake-3043",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "On a compatible trained checkpoint or an observed state-growth failure, record state norm and logits by context length, precision and reset/replay mode before selecting fused or chunkwise kernels."
      ]
    },
    {
      "id": "intake-3044",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Replay recorded return-turn timelines under identical unified KV and RAM limits, distinguishing save-before-purge, candidate replacement and bounded restore retry."
      ]
    },
    {
      "id": "intake-3045",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Build a pinned rebase fixture manifest for scalar, channel, expert and channel-by-expert scales with positive and negative CPU reference outputs."
      ]
    },
    {
      "id": "intake-3046",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked."
      ]
    },
    {
      "id": "intake-3047",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Compare retained MI210 TileLang build failures and archived reduction code with the tagged single-wave workspace predicate, recording exact compatibility requirements before any native trial."
      ]
    },
    {
      "id": "intake-3048",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "When a CPU tile with provably independent outputs and material incumbent time appears, compare identical serial and grid-parallel builds under matched optimization and NPS4 placement."
      ]
    },
    {
      "id": "intake-3049",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/context-and-token-economy.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Replay range collapse and tagged original-event retrieval against the incumbent compactor on frozen tool-use histories, measuring evidence recovery, task correctness and total tokens.",
        "When observed edits leave a material reusable suffix, compare full recompute, exact prefix-only reuse and approximate selective suffix repair before proposing local activation."
      ]
    },
    {
      "id": "intake-3050",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "When observed edits leave a material reusable suffix, compare full recompute, exact prefix-only reuse and approximate selective suffix repair before proposing local activation."
      ]
    },
    {
      "id": "intake-3051",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Quantify the remaining recurrent read-copy time after the snapshot write optimization.",
      "implementation_ref": "Root 1f30474ac. llama.cpp b1e1864cb src/llama-graph.cpp::build_rs, src/models/delta-net-base.cpp; root handoff KPF-STATE-COPY-CENSUS",
      "gap": "C22 invokes the main gather. Its write-side snapshot optimization answers a different question. The existing census already owns rollback, slot reuse and phase transitions.",
      "operational_change": "Extend the existing census with an eligibility column for the upstream read-side cache-row view; annotate each retained CPU/HIP dispatch with gather bytes, time, dtype and alias/ownership exclusions.",
      "benefit_direction": "Quantify the remaining recurrent read-copy time after the snapshot write optimization.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Freeze the 27B/A3B request traces, graph and store hashes. Split by request, retain a later window and report eligible/total, missing/inconclusive and bytes/time per forward. Baseline is the actual C22 gather. Keep full preallocation, reset/zeroing, nonidentity, extra state, custom/BF16 conversion, rollback snapshots and packed replay inputs separate. For a surviving candidate compare recurrent/conv and output hashes after reset, reuse, replay and rollback, plus non-fused chunk ordering and real wall time. Stop if eligible cost cannot clear the existing serving noise floor.",
      "closure_basis": "C22 invokes the main gather. Its write-side snapshot optimization answers a different question. The existing census already owns rollback, slot reuse and phase transitions."
    },
    "P2": {
      "project_objective": "Decide whether any served C22 GDN route still pays for scalar state or Q/K loads.",
      "implementation_ref": "Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/gated_delta_net.cu::gdn_fused_try; GDN-FUSED-SERVED-GATE and NP2 closed",
      "gap": "The native wave64 S_v128 fallback has two rows per lane. Several served rows/fused variants already vectorize. A literal upstream guard can be dead code.",
      "operational_change": "Join retained DF2 verify and decode dispatches to the C22 GDN code objects and bound the time in eligible scalar loads before considering a remap.",
      "benefit_direction": "Decide whether any served C22 GDN route still pays for scalar state or Q/K loads.",
      "owner": "handoffs/active/autokernel-loop.md",
      "execution_conditions": "Record wave width, lanes per column, rows per lane, aligned base/stride/offset for state and Q/K, KDA, K=1 vs K>1 and replay snapshots. Freeze all observed symbols and a held-out request window, including zero hits. Compare existing scalar, vector and scalar-load/quad-mapped paths. ISA dwordx4 proves width, not transaction coalescing; require memory counters, per-state parity and the existing deterministic/KLD checks before any isolated candidate can advance to a served comparison.",
      "closure_basis": "The native wave64 S_v128 fallback has two rows per lane. Several served rows/fused variants already vectorize. A literal upstream guard can be dead code."
    },
    "P3": {
      "project_objective": "Identify real nonzero IQ2/IQ3 decode work that can benefit from carry-free sign negation.",
      "implementation_ref": "Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/vecdotq.cuh::unpack_ksigns; IQ4-PERM-PLACEMENT; Inkling per-tensor type inventory",
      "gap": "Parity is already register-based. IQ4 codebooks, Zero/−128, and IQ1_S layers in the IQ3_S artifact cannot silently inherit the proof.",
      "operational_change": "Classify live IQ2/IQ3 MMVQ and MMQ shapes and exhaustively compare the candidate byte-negation against their current signed decode before choosing a kernel variant.",
      "benefit_direction": "Identify real nonzero IQ2/IQ3 decode work that can benefit from carry-free sign negation.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Use the pinned tables and tensor manifests; hold out model/shape families. Save type/sign/code pairs and all mismatches, excluded types, row hits and static/dynamic instruction counts including spills. Baseline is existing popcount plus vector compare/subtract. Stage served work only if exact for all applicable pairs and measured decode time can beat A/A variation. For Zen 5 compare native lane masks and widening only on an actual CPU bottleneck.",
      "closure_basis": "Parity is already register-based. IQ4 codebooks, Zero/−128, and IQ1_S layers in the IQ3_S artifact cannot silently inherit the proof."
    },
    "P4": {
      "project_objective": "Protect scale-axis semantics at the next ggml rebase or model import.",
      "implementation_ref": "Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml.c, src/llama-graph.cpp; root FOLD-CENSUS-1; b12818 ggml_mul_mat and ggml_mul_mat_id",
      "gap": "The fork has prior narrow NVFP4 overlap. Scale sidecars, graph builder, M(O)E indexing, CPU repack and backend rejection all affect correctness.",
      "operational_change": "Build a pinned rebase fixture manifest for scalar, channel, expert and channel-by-expert scales with positive and negative CPU reference outputs.",
      "benefit_direction": "Protect scale-axis semantics at the next ggml rebase or model import.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Use independent dense/routed microtensors and deliberately distinct per-axis scales, absent/wrong shape and F32-type negatives. Check views, split weights, LoRA and fallback declarations including the MoE cache. Preserve raw outputs and precise placement/refusal for all cases, hold out an expert permutation. Require agreement vs explicit F32 epilogue and no silent CPU fallback before a HIP compatibility run. Compare HBM/DDR bytes and conversion cost only when actual scaled models require it.",
      "closure_basis": "The fork has prior narrow NVFP4 overlap. Scale sidecars, graph builder, M(O)E indexing, CPU repack and backend rejection all affect correctness."
    },
    "P5": {
      "project_objective": "Measure whether one thread per short row addresses material local reduction time.",
      "implementation_ref": "Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/sumrows.cu::ggml_cuda_op_sum_rows, softmax.cu; AK-SHORT-ROW-CENSUS",
      "gap": "The earlier census was about weight matmuls. SUM_ROWS has a separate backend entry path. Local incidence of tiny reduction rows is unknown.",
      "operational_change": "Count SOFT_MAX and SUM_ROWS ncols≤8 in retained served GPU traces, with shape, dispatch entry, summed kernel time and a full-request upper bound.",
      "benefit_direction": "Measure whether one thread per short row addresses material local reduction time.",
      "owner": "handoffs/active/autokernel-loop.md",
      "execution_conditions": "Freeze eligible workloads and hold out later traces. Retain zeros, missing shapes, partial joins, row strides, masks and tail widths. Compare current block/row to one thread/row only for a material bin; test 1–8 and adjacent widths, FP32 reference, noncontiguous/masked cases. AMD wave64 and CPU SIMD across rows have distinct thresholds. Stop on negligible recoverable wall time.",
      "closure_basis": "The earlier census was about weight matmuls. SUM_ROWS has a separate backend entry path. Local incidence of tiny reduction rows is unknown."
    },
    "P6": {
      "project_objective": "Determine whether publisher-mixed GGUFs deserve a separate Base evaluation arm.",
      "implementation_ref": "Root 1f30474ac. INK2-MEAS-2, INK2-INKBLOT-ART/PAIR/SLOTS, INK2-MI210-PLACE-1 in model-evaluation-queue.md",
      "gap": "The existing paired Inkblot attribution requires the same quant on both sides. A GSQ-RCO Base arm answers a different quality/placement question. A Base model can contain unsupported IQ1_S/Q2_0 tensors despite its headline type.",
      "operational_change": "Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked.",
      "benefit_direction": "Determine whether publisher-mixed GGUFs deserve a separate Base evaluation arm.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Control against same Base checkpoint, same passes, tokenizer/template, sampling, native runtime, quantization and expert placement identified per tensor. Compare candidate allocation at matched bytes using held-out prompts, pre-sampler KLD/same-top and independent graded outputs; separate parse failures, caps, timeouts and fallback. Do not replace the matched Base/Inkblot pair. Retain raw outputs, draft vs non-draft and host embedding/KV/scratch costs. No source-reported task average counts as a local result.",
      "closure_basis": "The existing paired Inkblot attribution requires the same quant on both sides. A GSQ-RCO Base arm answers a different quality/placement question. A Base model can contain unsupported IQ1_S/Q2_0 tensors despite its headline type."
    },
    "P7": {
      "project_objective": "Prove retained kernel patches can serve as verified donors after workspace cleanup.",
      "implementation_ref": "Root 1f30474ac. AKX-PARETO-RETAIN, AK-WM-3 and the immutable source-candidate archive in autokernel-loop.md",
      "gap": "Retention and Pareto ranking exist; a reproducible donor/founder/incumbent replay under the existing gate is the distinct operational question.",
      "operational_change": "Replay archived donor and parent identities after workspace removal and bind reconstructed patch bytes to the existing verifier and promotion receipts.",
      "benefit_direction": "Prove retained kernel patches can serve as verified donors after workspace cleanup.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Pin successful, failed, retained-only, missing and changed-digest fixtures with a later archive record. Check all requested donors, exact bytes, acceptance, independent resource/numerical guards and explicit abstentions. Accept only if valid records reconstruct and invalid cases cannot promote. No search budget or multi-GPU deployment implied.",
      "closure_basis": "Retention and Pareto ranking exist; a reproducible donor/founder/incumbent replay under the existing gate is the distinct operational question."
    },
    "M8": {
      "project_objective": "Compare deterministic cost-tier routing on verified workflow steps only when sufficient local costs exist.",
      "implementation_ref": "Root 1f30474ac. AKX routing and GEAK e2e_workflow/routing/tier_map.js @ b22cf523",
      "gap": "The release supplies a control design and no isolated routing uplift; a pooled MI300X workflow comparison is a different endpoint.",
      "operational_change": "When phase-labeled cost, verifier and fallback receipts exist for multiple worker tiers, replay a fixed routing map on a later batch at equal verification quality.",
      "benefit_direction": "Compare deterministic cost-tier routing on verified workflow steps only when sufficient local costs exist.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Track all attempted steps, one fallback, model/turn cost and verified completions. Keep single-GPU fusion search separate from the eight-device example. No routing change until the replay demonstrates lower total cost at equal accepted outcomes.",
      "closure_basis": "The release supplies a control design and no isolated routing uplift; a pooled MI300X workflow comparison is a different endpoint."
    },
    "P9": {
      "project_objective": "Test a concrete gfx90a compiler backend improvement without conflating it with ROCm 10 or WMMA.",
      "implementation_ref": "Root 1f30474ac. AKX-ALL-28 v0.1.15 compile record and TileLang #3959 reduce.cc",
      "gap": "The earlier MI210 build required compatibility shims. The upstream author checked MI250X at 6.2.4 on an earlier commit; the current local 6.2 build and hot-path eligibility remain open.",
      "operational_change": "Compare retained MI210 TileLang build failures and archived reduction code with the tagged single-wave workspace predicate, recording exact compatibility requirements before any native trial.",
      "benefit_direction": "Test a concrete gfx90a compiler backend improvement without conflating it with ROCm 10 or WMMA.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Freeze one-wave and cross-wave reference reductions, targets 32 and 64, compiler and flags. Preserve rejected builds, emitted LDS/barriers and PyTorch scalar reference across sizes. Use an unchanged multi-wave case and held-out tail. A later isolated build must prove the same live operator saves time; four-to-two barriers alone never constitutes a speed result.",
      "closure_basis": "The earlier MI210 build required compatibility shims. The upstream author checked MI250X at 6.2.4 on an earlier commit; the current local 6.2 build and hot-path eligibility remain open."
    },
    "M10": {
      "project_objective": "Qualify an OpenMP grid for a real CPU compute/prefill tile with independent iterations.",
      "implementation_ref": "Root 1f30474ac. TileLang #3109 materialize_cpu_parallel_grid and C/LLVM lowerers; AKX CPU path",
      "gap": "The pass defaults off. Serial fallback for overlapping writes, opaque calls or tiny grids can erase a headline assumption. No Zen 5 timings exist in these sources.",
      "operational_change": "When a CPU tile with provably independent outputs and material incumbent time appears, compare identical serial and grid-parallel builds under matched optimization and NPS4 placement.",
      "benefit_direction": "Qualify an OpenMP grid for a real CPU compute/prefill tile with independent iterations.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Use actual C/LLVM backend, thread cap, OMP placement, grid trip threshold, negative alias case, one-thread baseline and held-out tail sizes. Price OpenMP runtime and nested parallelism. No extrapolation to bandwidth-bound decode.",
      "closure_basis": "The pass defaults off. Serial fallback for overlapping writes, opaque calls or tiny grids can erase a headline assumption. No Zen 5 timings exist in these sources."
    },
    "P11": {
      "project_objective": "Make a bounded comparison between model-selected and harness-selected compaction on real agent histories.",
      "implementation_ref": "Root 1f30474ac. epyc-orchestrator 59a1d469 src/graph/compaction.py::_maybe_compact_context; existing NOOA record and pinned EventManager.collapse",
      "gap": "The current index-summary flow and W66 stable-prefix preservation do not measure replacing a selected event range and retrieving original evidence under a fixed token budget.",
      "operational_change": "Replay range collapse and tagged original-event retrieval against the incumbent compactor on frozen tool-use histories, measuring evidence recovery, task correctness and total tokens.",
      "benefit_direction": "Make a bounded comparison between model-selected and harness-selected compaction on real agent histories.",
      "owner": "handoffs/active/context-and-token-economy.md",
      "execution_conditions": "Use immutable same-input histories, held-out sessions, 80%-style matched-budget baseline plus no-collapse where feasible. Exercise overlap, nesting, repeated range, missing IDs and abstention. Maintain format and tool-state checks, successful artifacts, all invalid/censored/failed runs, compactor compute and model call count; early failure cannot count as savings. Bind authorization separately before live activation.",
      "closure_basis": "The current index-summary flow and W66 stable-prefix preservation do not measure replacing a selected event range and retrieving original evidence under a fixed token budget."
    },
    "M12": {
      "project_objective": "Keep approximate suffix-cache reuse separate from exact prefix hits.",
      "implementation_ref": "Root 1f30474ac. W66 prefix evidence and C22 prompt restore; SGLang Qwen3.6-27B approximate suffix experiment",
      "gap": "After a mid-history edit the retained suffix tokens may be equal while their contextual K/V no longer is. W66 did not exercise this mechanism.",
      "operational_change": "When observed edits leave a material reusable suffix, compare full recompute, exact prefix-only reuse and approximate selective suffix repair before proposing local activation.",
      "benefit_direction": "Keep approximate suffix-cache reuse separate from exact prefix hits.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Freeze reversed request order and edit location, stale dependent facts, suffix lengths, matched backend, and cold-cache controls. Save per-token divergence, task acceptance, TTFT, joint wall and recomputed tokens on held-out histories. Count invalid/missing/aborted outputs. Advance only with an authorized fidelity margin and attributable wall savings.",
      "closure_basis": "After a mid-history edit the retained suffix tokens may be equal while their contextual K/V no longer is. W66 did not exercise this mechanism."
    },
    "P13": {
      "project_objective": "Verify authorization always consults the trusted ordered user-turn record across compaction.",
      "implementation_ref": "Root 1f30474ac. epyc-orchestrator 59a1d469 src/graph/compaction.py, src/graph/approval_gate.py, src/tool_policy.py and their tests",
      "gap": "The local compactor produces model-facing derived text. Its existence establishes neither a vulnerability nor a guarantee about authorization input. Direct policy, persisted resume and delegated tools are distinct consumers.",
      "operational_change": "Trace trusted user turns from ingress to approval after compaction and resume, then exercise inert fixtures for exact content, order, provenance and completeness.",
      "benefit_direction": "Verify authorization always consults the trusted ordered user-turn record across compaction.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Use a frozen benign action/permission matrix with a trusted original projection and unmodified baseline. Cover missing, duplicated and reordered entries, derived summaries and delegated records without executing external actions. Compare every allow/deny/abstain and record failures; hold out resume sessions. If all consumers already enforce the contract, cite the binding tests and close. Otherwise repair the narrowest trust-boundary consumer before any live activation.",
      "closure_basis": "The local compactor produces model-facing derived text. Its existence establishes neither a vulnerability nor a guarantee about authorization input. Direct policy, persisted resume and delegated tools are distinct consumers."
    },
    "M14": {
      "project_objective": "Recognize the operator/state requirements of a future Stable GDN-2 checkpoint.",
      "implementation_ref": "Root 1f30474ac. GDN-FUSED-VARIANT, KPF-STATE-COPY-CENSUS; recurrent vs hybrid SSM state",
      "gap": "The new erase/write equations require compatible trained weights. State growth is a mathematical/training result, not measured local inference instability.",
      "operational_change": "On a compatible trained checkpoint or an observed state-growth failure, record state norm and logits by context length, precision and reset/replay mode before selecting fused or chunkwise kernels.",
      "benefit_direction": "Recognize the operator/state requirements of a future Stable GDN-2 checkpoint.",
      "owner": "handoffs/active/autokernel-loop.md",
      "execution_conditions": "Use the same weights and token stream, normalize state and output comparisons, and distinguish recurrent, hybrid and compute precision. CPU and GPU can both run a diagnostic reference; published RULER numbers do not select a local kernel.",
      "closure_basis": "The new erase/write equations require compatible trained weights. State growth is a mathematical/training result, not measured local inference instability."
    },
    "P15": {
      "project_objective": "Separate RAM-cache restore failures under pressure from template-prefix changes.",
      "implementation_ref": "Root 1f30474ac. epyc-llama C22 tools/server/server-context.cpp::select_slot and cache_idle_slots handling; kv-cache-program KVU-16; prior idle-save stall intake-2809",
      "gap": "Returning-turn TTFT depends on the eager idle pass, RAM cache, eligible unified capacity and target survival. W66 used split slots, with a different symptom.",
      "operational_change": "Replay recorded return-turn timelines under identical unified KV and RAM limits, distinguishing save-before-purge, candidate replacement and bounded restore retry.",
      "benefit_direction": "Separate RAM-cache restore failures under pressure from template-prefix changes.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Pin return episodes, idle policy, cache identity and source/store. Compare baseline pass-on, baseline pass-off and candidate pass-off; add candidate pass-on if testing production interaction. Keep cache-disabled and split-slot controls. Hold out a later pressure trace. Record every attempted save/restore/retry, bytes, blocked tick, misses, p50 TTFT/p99 visible gap, full recomputes and total wall. Stop for no eligible failed restores or if transfer stalls erase the gain.",
      "closure_basis": "Returning-turn TTFT depends on the eager idle pass, RAM cache, eligible unified capacity and target survival. W66 used split slots, with a different symptom."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "S1-3",
      "source_ref": "intake-3035#record build_rs move count",
      "implementation_ref": "Root 1f30474ac. llama.cpp b1e1864cb src/llama-graph.cpp::build_rs, src/models/delta-net-base.cpp; root handoff KPF-STATE-COPY-CENSUS",
      "mechanism": "The in-place branch avoids moving the main recurrent rows.",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "Extend the existing census with an eligibility column for the upstream read-side cache-row view; annotate each retained CPU/HIP dispatch with gather bytes, time, dtype and alias/ownership exclusions.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-1"
      ],
      "basis": "C22 invokes the main gather. Its write-side snapshot optimization answers a different question. The existing census already owns rollback, slot reuse and phase transitions."
    },
    {
      "scan_id": "S2-1",
      "source_ref": "intake-3033#record allow_vec4 predicate, L87",
      "implementation_ref": "Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/gated_delta_net.cu::gdn_fused_try; GDN-FUSED-SERVED-GATE and NP2 closed",
      "mechanism": "The vector specialization requires non-KDA, rows per lane divisible by four and state width of at least 64.",
      "consumer": "handoffs/active/autokernel-loop.md",
      "application": "Join retained DF2 verify and decode dispatches to the C22 GDN code objects and bound the time in eligible scalar loads before considering a remap.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-2"
      ],
      "basis": "The native wave64 S_v128 fallback has two rows per lane. Several served rows/fused variants already vectorize. A literal upstream guard can be dead code."
    },
    {
      "scan_id": "S3-2",
      "source_ref": "intake-3034#record sign negation helper L331",
      "implementation_ref": "Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/vecdotq.cuh::unpack_ksigns; IQ4-PERM-PLACEMENT; Inkling per-tensor type inventory",
      "mechanism": "A word-level XOR and add implement signed-byte negation for the supported nonzero grid.",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "Classify live IQ2/IQ3 MMVQ and MMQ shapes and exhaustively compare the candidate byte-negation against their current signed decode before choosing a kernel variant.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-3"
      ],
      "basis": "Parity is already register-based. IQ4 codebooks, Zero/−128, and IQ1_S layers in the IQ3_S artifact cannot silently inherit the proof."
    },
    {
      "scan_id": "S3-6",
      "source_ref": "intake-3038#record Quantization procedure L171",
      "implementation_ref": "Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/vecdotq.cuh::unpack_ksigns; IQ4-PERM-PLACEMENT; Inkling per-tensor type inventory",
      "mechanism": "RCO assigns each tensor a quantization type under a global budget.",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "Classify live IQ2/IQ3 MMVQ and MMQ shapes and exhaustively compare the candidate byte-negation against their current signed decode before choosing a kernel variant.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-3"
      ],
      "basis": "Parity is already register-based. IQ4 codebooks, Zero/−128, and IQ1_S layers in the IQ3_S artifact cannot silently inherit the proof."
    },
    {
      "scan_id": "S4-4",
      "source_ref": "intake-3036#record release change log, scale layout",
      "implementation_ref": "Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml.c, src/llama-graph.cpp; root FOLD-CENSUS-1; b12818 ggml_mul_mat and ggml_mul_mat_id",
      "mechanism": "The release distinguishes four weight-scale layouts.",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "Build a pinned rebase fixture manifest for scalar, channel, expert and channel-by-expert scales with positive and negative CPU reference outputs.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-4"
      ],
      "basis": "The fork has prior narrow NVFP4 overlap. Scale sidecars, graph builder, M(O)E indexing, CPU repack and backend rejection all affect correctness."
    },
    {
      "scan_id": "S4-13",
      "source_ref": "intake-3045#record ggml_mul_mat_ext L3418",
      "implementation_ref": "Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml.c, src/llama-graph.cpp; root FOLD-CENSUS-1; b12818 ggml_mul_mat and ggml_mul_mat_id",
      "mechanism": "The API requires a weight scale when the storage type needs scaling.",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "Build a pinned rebase fixture manifest for scalar, channel, expert and channel-by-expert scales with positive and negative CPU reference outputs.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-4"
      ],
      "basis": "The fork has prior narrow NVFP4 overlap. Scale sidecars, graph builder, M(O)E indexing, CPU repack and backend rejection all affect correctness."
    },
    {
      "scan_id": "S5-5",
      "source_ref": "intake-3037#record short dispatcher L145",
      "implementation_ref": "Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/sumrows.cu::ggml_cuda_op_sum_rows, softmax.cu; AK-SHORT-ROW-CENSUS",
      "mechanism": "The proposed short softmax cutoff is 8 columns.",
      "consumer": "handoffs/active/autokernel-loop.md",
      "application": "Count SOFT_MAX and SUM_ROWS ncols≤8 in retained served GPU traces, with shape, dispatch entry, summed kernel time and a full-request upper bound.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-5"
      ],
      "basis": "The earlier census was about weight matmuls. SUM_ROWS has a separate backend entry path. Local incidence of tiny reduction rows is unknown."
    },
    {
      "scan_id": "S6-6",
      "source_ref": "intake-3038#record Quantization procedure L171",
      "implementation_ref": "Root 1f30474ac. INK2-MEAS-2, INK2-INKBLOT-ART/PAIR/SLOTS, INK2-MI210-PLACE-1 in model-evaluation-queue.md",
      "mechanism": "RCO assigns each tensor a quantization type under a global budget.",
      "consumer": "handoffs/active/model-evaluation-queue.md",
      "application": "Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-6"
      ],
      "basis": "The existing paired Inkblot attribution requires the same quant on both sides. A GSQ-RCO Base arm answers a different quality/placement question. A Base model can contain unsupported IQ1_S/Q2_0 tensors despite its headline type."
    },
    {
      "scan_id": "S6-14",
      "source_ref": "intake-3046#record §2 AIME",
      "implementation_ref": "Root 1f30474ac. INK2-MEAS-2, INK2-INKBLOT-ART/PAIR/SLOTS, INK2-MI210-PLACE-1 in model-evaluation-queue.md",
      "mechanism": "The AIME procedure samples each problem ten times.",
      "consumer": "handoffs/active/model-evaluation-queue.md",
      "application": "Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-6"
      ],
      "basis": "The existing paired Inkblot attribution requires the same quant on both sides. A GSQ-RCO Base arm answers a different quality/placement question. A Base model can contain unsupported IQ1_S/Q2_0 tensors despite its headline type."
    },
    {
      "scan_id": "S6-19",
      "source_ref": "intake-3051#record What I’m Running Now, corpus",
      "implementation_ref": "Root 1f30474ac. INK2-MEAS-2, INK2-INKBLOT-ART/PAIR/SLOTS, INK2-MI210-PLACE-1 in model-evaluation-queue.md",
      "mechanism": "The fidelity corpus contains 192 long samples.",
      "consumer": "handoffs/active/model-evaluation-queue.md",
      "application": "Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-6"
      ],
      "basis": "The existing paired Inkblot attribution requires the same quant on both sides. A GSQ-RCO Base arm answers a different quality/placement question. A Base model can contain unsupported IQ1_S/Q2_0 tensors despite its headline type."
    },
    {
      "scan_id": "S7-7",
      "source_ref": "intake-3039#record GEAK-evo release section",
      "implementation_ref": "Root 1f30474ac. AKX-PARETO-RETAIN, AK-WM-3 and the immutable source-candidate archive in autokernel-loop.md",
      "mechanism": "Evolution can select archived candidates as parents or donors.",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "Replay archived donor and parent identities after workspace removal and bind reconstructed patch bytes to the existing verifier and promotion receipts.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-7"
      ],
      "basis": "Retention and Pareto ranking exist; a reproducible donor/founder/incumbent replay under the existing gate is the distinct operational question."
    },
    {
      "scan_id": "S8-7",
      "source_ref": "intake-3039#record GEAK-evo release section",
      "implementation_ref": "Root 1f30474ac. AKX routing and GEAK e2e_workflow/routing/tier_map.js @ b22cf523",
      "mechanism": "Evolution can select archived candidates as parents or donors.",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "When phase-labeled cost, verifier and fallback receipts exist for multiple worker tiers, replay a fixed routing map on a later batch at equal verification quality.",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-NOV28-8"
      ],
      "basis": "The release supplies a control design and no isolated routing uplift; a pooled MI300X workflow comparison is a different endpoint."
    },
    {
      "scan_id": "S9-8",
      "source_ref": "intake-3040#record ROCm / reductions",
      "implementation_ref": "Root 1f30474ac. AKX-ALL-28 v0.1.15 compile record and TileLang #3959 reduce.cc",
      "mechanism": "Single-wave reductions can avoid the LDS reduction workspace.",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "Compare retained MI210 TileLang build failures and archived reduction code with the tagged single-wave workspace predicate, recording exact compatibility requirements before any native trial.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-9"
      ],
      "basis": "The earlier MI210 build required compatibility shims. The upstream author checked MI250X at 6.2.4 on an earlier commit; the current local 6.2 build and hot-path eligibility remain open."
    },
    {
      "scan_id": "S9-15",
      "source_ref": "intake-3047#record Approach, validation",
      "implementation_ref": "Root 1f30474ac. AKX-ALL-28 v0.1.15 compile record and TileLang #3959 reduce.cc",
      "mechanism": "The author tested the change on MI250X gfx90a under ROCm 6.2.4.",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "Compare retained MI210 TileLang build failures and archived reduction code with the tagged single-wave workspace predicate, recording exact compatibility requirements before any native trial.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-9"
      ],
      "basis": "The earlier MI210 build required compatibility shims. The upstream author checked MI250X at 6.2.4 on an earlier commit; the current local 6.2 build and hot-path eligibility remain open."
    },
    {
      "scan_id": "S10-8",
      "source_ref": "intake-3040#record ROCm / reductions",
      "implementation_ref": "Root 1f30474ac. TileLang #3109 materialize_cpu_parallel_grid and C/LLVM lowerers; AKX CPU path",
      "mechanism": "Single-wave reductions can avoid the LDS reduction workspace.",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "When a CPU tile with provably independent outputs and material incumbent time appears, compare identical serial and grid-parallel builds under matched optimization and NPS4 placement.",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-NOV28-10"
      ],
      "basis": "The pass defaults off. Serial fallback for overlapping writes, opaque calls or tiny grids can erase a headline assumption. No Zen 5 timings exist in these sources."
    },
    {
      "scan_id": "S10-16",
      "source_ref": "intake-3048#record pass_config.py L249",
      "implementation_ref": "Root 1f30474ac. TileLang #3109 materialize_cpu_parallel_grid and C/LLVM lowerers; AKX CPU path",
      "mechanism": "Grid-loop parallelization defaults to disabled.",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "When a CPU tile with provably independent outputs and material incumbent time appears, compare identical serial and grid-parallel builds under matched optimization and NPS4 placement.",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-NOV28-10"
      ],
      "basis": "The pass defaults off. Serial fallback for overlapping writes, opaque calls or tiny grids can erase a headline assumption. No Zen 5 timings exist in these sources."
    },
    {
      "scan_id": "S11-9",
      "source_ref": "intake-3041#record §6 Figure 9",
      "implementation_ref": "Root 1f30474ac. epyc-orchestrator 59a1d469 src/graph/compaction.py::_maybe_compact_context; existing NOOA record and pinned EventManager.collapse",
      "mechanism": "Kimi used 41% fewer cumulative input tokens in the reported comparison.",
      "consumer": "handoffs/active/context-and-token-economy.md",
      "application": "Replay range collapse and tagged original-event retrieval against the incumbent compactor on frozen tool-use histories, measuring evidence recovery, task correctness and total tokens.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-11"
      ],
      "basis": "The current index-summary flow and W66 stable-prefix preservation do not measure replacing a selected event range and retrieving original evidence under a fixed token budget."
    },
    {
      "scan_id": "S11-17",
      "source_ref": "intake-3049#record §3.1 Synchronization",
      "implementation_ref": "Root 1f30474ac. epyc-orchestrator 59a1d469 src/graph/compaction.py::_maybe_compact_context; existing NOOA record and pinned EventManager.collapse",
      "mechanism": "KV eviction waits for the current main turn to finish.",
      "consumer": "handoffs/active/context-and-token-economy.md",
      "application": "Replay range collapse and tagged original-event retrieval against the incumbent compactor on frozen tool-use histories, measuring evidence recovery, task correctness and total tokens.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-11"
      ],
      "basis": "The current index-summary flow and W66 stable-prefix preservation do not measure replacing a selected event range and retrieving original evidence under a fixed token budget."
    },
    {
      "scan_id": "S12-9",
      "source_ref": "intake-3041#record §6 Figure 9",
      "implementation_ref": "Root 1f30474ac. W66 prefix evidence and C22 prompt restore; SGLang Qwen3.6-27B approximate suffix experiment",
      "mechanism": "Kimi used 41% fewer cumulative input tokens in the reported comparison.",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "When observed edits leave a material reusable suffix, compare full recompute, exact prefix-only reuse and approximate selective suffix repair before proposing local activation.",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-NOV28-12"
      ],
      "basis": "After a mid-history edit the retained suffix tokens may be equal while their contextual K/V no longer is. W66 did not exercise this mechanism."
    },
    {
      "scan_id": "S12-17",
      "source_ref": "intake-3049#record §3.1 Synchronization",
      "implementation_ref": "Root 1f30474ac. W66 prefix evidence and C22 prompt restore; SGLang Qwen3.6-27B approximate suffix experiment",
      "mechanism": "KV eviction waits for the current main turn to finish.",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "When observed edits leave a material reusable suffix, compare full recompute, exact prefix-only reuse and approximate selective suffix repair before proposing local activation.",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-NOV28-12"
      ],
      "basis": "After a mid-history edit the retained suffix tokens may be equal while their contextual K/V no longer is. W66 did not exercise this mechanism."
    },
    {
      "scan_id": "S12-18",
      "source_ref": "intake-3050#record §4.2 first paragraph",
      "implementation_ref": "Root 1f30474ac. W66 prefix evidence and C22 prompt restore; SGLang Qwen3.6-27B approximate suffix experiment",
      "mechanism": "Under approximate reuse the same request can yield different responses after different cache histories.",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "When observed edits leave a material reusable suffix, compare full recompute, exact prefix-only reuse and approximate selective suffix repair before proposing local activation.",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-NOV28-12"
      ],
      "basis": "After a mid-history edit the retained suffix tokens may be equal while their contextual K/V no longer is. W66 did not exercise this mechanism."
    },
    {
      "scan_id": "S13-10",
      "source_ref": "intake-3042#record §IV, Figure 2",
      "implementation_ref": "Root 1f30474ac. epyc-orchestrator 59a1d469 src/graph/compaction.py, src/graph/approval_gate.py, src/tool_policy.py and their tests",
      "mechanism": "The authorizer can receive the original authenticated user turns after compaction.",
      "consumer": "handoffs/active/harness-program.md",
      "application": "Trace trusted user turns from ingress to approval after compaction and resume, then exercise inert fixtures for exact content, order, provenance and completeness.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-13"
      ],
      "basis": "The local compactor produces model-facing derived text. Its existence establishes neither a vulnerability nor a guarantee about authorization input. Direct policy, persisted resume and delegated tools are distinct consumers."
    },
    {
      "scan_id": "S14-11",
      "source_ref": "intake-3043#record §4.2 Proposition 4.1",
      "implementation_ref": "Root 1f30474ac. GDN-FUSED-VARIANT, KPF-STATE-COPY-CENSUS; recurrent vs hybrid SSM state",
      "mechanism": "The symmetric erase operator is nonexpansive under the stated assumptions.",
      "consumer": "handoffs/active/autokernel-loop.md",
      "application": "On a compatible trained checkpoint or an observed state-growth failure, record state norm and logits by context length, precision and reset/replay mode before selecting fused or chunkwise kernels.",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-NOV28-14"
      ],
      "basis": "The new erase/write equations require compatible trained weights. State growth is a mathematical/training result, not measured local inference instability."
    },
    {
      "scan_id": "S15-12",
      "source_ref": "intake-3044#record server-context.cpp, unified retry guard",
      "implementation_ref": "Root 1f30474ac. epyc-llama C22 tools/server/server-context.cpp::select_slot and cache_idle_slots handling; kv-cache-program KVU-16; prior idle-save stall intake-2809",
      "mechanism": "The loop can retry only while the cache has a better candidate and idle-slot clearing succeeds.",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "Replay recorded return-turn timelines under identical unified KV and RAM limits, distinguishing save-before-purge, candidate replacement and bounded restore retry.",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-NOV28-15"
      ],
      "basis": "Returning-turn TTFT depends on the eager idle pass, RAM cache, eligible unified capacity and target survival. W66 used split slots, with a different symptom."
    }
  ],
  "actionable_additions": [],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "While the worker model executes on the above brief, Run the research-intake skill on the following sources: https://github.com/ggml-org/llama.cpp/pull/33208 https://github.com/ggml-org/llama.cpp/pull/33207 https://github.com/ggml-org/llama.cpp/pull/30139 https://github.com/ggml-org/llama.cpp/releases/tag/b12818 https://github.com/ggml-org/llama.cpp/pull/33187 https://huggingface.co/ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF https://github.com/AMD-AGI/GEAK/releases/tag/v4.3.0 https://github.com/tile-ai/tilelang/releases/tag/v0.1.16 https://arxiv.org/abs/2611.34147 https://arxiv.org/abs/2611.32194 https://arxiv.org/abs/2611.34051 https://github.com/ggml-org/llama.cpp/pull/33177\n\nOperator steering (context for Stage 1 ranking and Stage 3 grounding, not authorization to write handoffs):\n\nKERNELS / LOW-LEVEL",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Operator scoped these sources and authorized research expansion through four sweeps. Handoff filing requires review of this plan."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "1. llama.cpp #33208 (HIP-only, closed temporarily, author to reopen): coalesced 128-bit float4 loads/stores for gated_delta_net state/Q/K when !KDA, rows_per_lane % 4 == 0, S_v >= 64 and 16-byte alignment, with scalar fallback. ISA audit: load_b32 51->3 on RDNA4, 57->21 on gfx942. RX 9070 XT: 27B GDN prefill microbench (H=48, NT=64) +31.63%, decode +1.25%; Qwen3.8-27B tg128 +7.43% (33.36->35.84 t/s), pp512 +6.59% (1194->1273); output NMSE 1.220e-14. Hardware: RDNA4/RDNA3.5/gfx942 audited; explicit CDNA wave64 mapping (lanes_per_col = 16) should build on gfx90a but is untested there.\n   Value: direct comparator/candidate for GGML_HIP_GDN_FUSED (GDN-FUSED-VARIANT r3, GDN-FUSED-SERVED-GATE) on the 27B DF2 verify round (INF-50 DFlash2); KLD gates and GGML_DETERMINISTIC identity before any served trial.\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: lane-to-row quad mapping at wave64, global_load_dwordx4 coalescing on gfx90a, alignment guards on strided views, replay/non-replay parity.)",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "The native wave64 S_v128 fallback has two rows per lane. Several served rows/fused variants already vectorize. A literal upstream guard can be dead code."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "2. llama.cpp #33207 (HIP-only draft): register-only SWAR carry-free two's-complement sign negation for IQ2_XXS/XS/S and IQ3_XXS/S (grids have no zero byte), popc parity instead of the ksigns table. Bit-exact over 2,228,224 combinations. VALU IQ3_S 243->183 on gfx942, 0 extra VMEM, 0 spills. RX 9070 XT: IQ3_S GEMV +22.63%, IQ2_XXS +19.76%; Qwen3.8-27B IQ3_S tg128 +6.19%, pp512 +4.42%; Q8_0 control -0.73% (noise). Hardware: RDNA4/RDNA3.5/gfx942 audited; not tested on gfx90a.\n   Value: IQ4-PERM-PLACEMENT (lane-local byte decode without constant-memory LUT loads), IQ2/IQ3 expert tensors in GSQ-RCO Inkling builds (INK2-INKBLOT), AutoKernel MMVQ/MMQ dequant candidates.\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: __constant__ LUT -> divergent global loads on AMDGPU, SWAR negation in VGPRs, popc parity; AVX-512 analogue via byte masks.)",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Parity is already register-based. IQ4 codebooks, Zero/−128, and IQ1_S layers in the IQ3_S artifact cannot silently inherit the proof."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "3. llama.cpp #30139 (merged Nov 27): recurrent/hybrid build_rs returns a view of cache rows instead of an identity get_rows copy. Removes a 3 MB read + 3 MB write per linear-attention layer per token on 27B; copy cost 209 us/token (27B), 108 us (35B-A3B). RTX 5090: Qwen3.6-27B tg128 1.019x, 35B-A3B 1.029x, pp unchanged. Hardware: graph-level, backend-agnostic, so applies to HIP gfx90a and EPYC CPU.\n   Value: KPF-STATE-COPY-CENSUS (kv-cache-program) and fork rebase; check interaction with DFlash2 rollback, slot reuse and the delta-net non-fused chunked path ordering.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "C22 invokes the main gather. Its write-side snapshot optimization answers a different question. The existing census already owns rollback, slot reuse and phase transitions."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "4. llama.cpp b12818 / #28898: ggml tensor scales (per-tensor, per-channel, per-expert, per-expert-per-channel) for FP8/NVFP4, optional activation scales on mul_mat/mul_mat_id, scale map applied in build_lora_mm, CPU tiled mul_mat applies scales, other backends reject scaled ops until supported, moe-cache workaround. No performance numbers. Hardware: FP8/NVFP4 have no gfx90a hardware path; CPU path present.\n   Value: fork rebase risk (model builders, moe-cache), per-channel scale handling for future direct FP8 safetensors conversion to INT8/FP16 on gfx90a/CPU; quantization-and-low-bit lane.\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: epilogue-MUL scale fusion, per-expert-per-channel scale layout, emulating FP8 scales via INT8/FP16 dequant.)",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "The fork has prior narrow NVFP4 overlap. Scale sidecars, graph builder, M(O)E indexing, CPU repack and backend rejection all affect correctness."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "5. llama.cpp #33187 (CUDA, open): one thread per row for soft_max and sum_rows when ncols <= 8, fastdiv row indexing. RTX PRO 6000 Hy4 flash Q2_K_XL decode 66->87 t/s at 8K, 39->73 at 32K, 17->48 at 107K; existing perf cases unchanged. Hardware: CUDA-tested only.\n   Value: AK-SHORT-ROW-CENSUS follow-up only if retained traces show short-row softmax/sum_rows dispatches.\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: block-per-row vs thread-per-row dispatch threshold at wave64.)",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "The earlier census was about weight matmuls. SUM_ROWS has a separate backend entry path. Local incidence of tiny reduction rows is unknown."
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "6. ISTA-DASLab Inkling-2-Mini GSQ-RCO GGUFs: GSQ per-tensor scalar quantization + RCO budgeted per-tensor type allocation; IQ2_S 2.75 / Q2_K_XL 3.00 / IQ3_XXS 3.25 / IQ3_S 3.50 bpw; IQ3_S 10.50 GB on GPU, 99.2% task-average recovery (87.86 vs 88.61; AIME25 98.33, GPQA-D 86.20, LCB v6 79.05 at xhigh); DSpark draft acceptance 65% and 36% on two prompts. Hardware: llama.cpp GGUF types (IQ1_S-IQ3_S gate/up experts, Q2_0/IQ4_NL down experts, IQ4_XS-Q8_0 dense), llama.cpp >= b12611; expected to run on gfx90a HIP and EPYC CPU, HIP coverage of Q2_0 unconfirmed.\n   Value: alternative Base artifact for INK2-INKBLOT-ART/PAIR/SLOTS (EVL-02); RCO allocation as a mixed-precision method to test under KLD gates (quantization-and-low-bit, INF-80 EXL3 comparison).",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "The existing paired Inkblot attribution requires the same quant on both sides. A GSQ-RCO Base arm answers a different quality/placement question. A Base model can contain unsupported IQ1_S/Q2_0 tensors despite its headline type."
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "7. GEAK v4.3.0 (AMD vendor agent tooling): opt-in GEAK-evo evolutionary mode (archived candidates as parents/donors under existing verification/promotion gates), mega mode for fused persistent multi-GPU MoE kernels, deterministic token-efficient model routing, ONNX Runtime HIP EP target. No speedup numbers in the release. Hardware: gfx942/gfx950, gfx1201, gfx1151; gfx90a not listed; mega mode needs a multi-GPU node such as 8x MI355X.\n   Value: AutoKernel controller design (evolutionary archive, cost-tier routing of worker tasks); prior intakes intake-674 (GEAK), intake-960 (perf_knowledge gfx90a coverage).\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: whether GEAK-evo runs with gfx90a profiler defaults; persistent fused-kernel search reduced to single-GPU MoE.)",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "Retention and Pareto ranking exist; a reproducible donor/founder/incumbent replay under the existing gate is the distinct operational question."
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "8. TileLang v0.1.16: Ascend 950 PTO backend, CuTeDSL expansion, NVRTC, ROCm gfx1200 FP16/BF16 WMMA linear shared layouts, ROCm 10 pip SDK, HIP E8M0/FP4 casts, CPU OpenMP grid-loop parallelization (tl.cpu_parallel). No performance numbers. Hardware: ROCm items target gfx1200/ROCm 10; nothing gfx90a-specific.\n   Value: tl.cpu_parallel for EPYC kernel prototyping; BitBLAS/TileLang substrate tracking (intake-2029).\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: linear shared-memory layouts vs gfx90a LDS bank behavior; OpenMP grid mapping onto NPS4.)\n\nINFERENCE SYSTEMS / HARNESS / POST-TRAINING",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "The earlier MI210 build required compatibility shims. The upstream author checked MI250X at 6.2.4 on an earlier commit; the current local 6.2 build and hot-path eligibility remain open."
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "9. Letting Models Manage Their Own Context (arXiv 2611.34147, NVIDIA NOOA): model-driven compaction via a context API (collapse + archived retrieval) vs harness compaction at 80% budget, budgets 8K-512K; GPT-6.1 21% -> 56% on OfficeQA Pro v2 at 32K; Kimi gains with up to 41% fewer input tokens; reusing the KV cache of the unchanged suffix after an edit cuts prefill by up to 15% per request with no measurable accuracy change. Hardware-agnostic.\n   Value: AP-W66-PAIR prefix retention, orchestrator post-compaction session-history search, llama-server KV editing/suffix reuse (context-and-token-economy, harness-program).",
      "disposition": "planned",
      "plan_ref": "P11",
      "reason": "The current index-summary flow and W66 stable-prefix preservation do not measure replacing a selected event range and retrieving original evidence under a fixed token budget."
    },
    {
      "seq": 11,
      "stage": 1,
      "verbatim": "10. LLM Agent Authorization Across Context Compaction (arXiv 2611.32194): Claude Code and Codex insert compaction summaries as user messages; Progent policy from a frontier compactor's summary admits the attacker's payee in 91% of cases vs none from the user's words; fix carries authenticated user turns verbatim; in 40 attacked AgentDojo episodes no attacker action completes. Hardware-agnostic.\n   Value: orchestrator compaction role assignment and MCP tool permissions (harness-program); eval rigor for compaction changes.",
      "disposition": "planned",
      "plan_ref": "P13",
      "reason": "The local compactor produces model-facing derived text. Its existence establishes neither a vulnerability nor a guarantee about authorization input. Direct policy, persisted resume and delegated tools are distinct consumers."
    },
    {
      "seq": 12,
      "stage": 1,
      "verbatim": "11. Stable Gated DeltaNet-2 (arXiv 2611.34051): symmetric erasure + decay-regulated residual writing, O(sqrt(T)) state-growth bound, chunkwise parallel retained; ~1.6B models: +6.80 points 128K RULER (recurrent; 11.62 vs GDN-2 4.82), +0.62 points across nine downstream tasks (hybrid). Hardware-agnostic; requires training.\n   Value: forward-look for Qwen-style GDN kernels (GDN-FUSED-VARIANT, AutoKernel mixer monitor), state-norm checks in long-context KV/state census.",
      "disposition": "planned",
      "plan_ref": "M14",
      "reason": "The new erase/write equations require compatible trained weights. State growth is a mathematical/training result, not measured local inference instability."
    },
    {
      "seq": 13,
      "stage": 1,
      "verbatim": "12. llama.cpp #33177 (open): save idle slots to prompt cache before purge and retry failed restores. A40, Qwen3-30B-A3B Q4_K_M, 16 slots, 64K unified KV, 8 GiB RAM cache: --no-cache-idle-slots total 124.6 s -> 87.0 s (master default 95.0 s); returning-turn TTFT p50 1.92 s -> 0.38 s; fully recomputed returning turns 54/72 -> 0; p99 TBT 551 -> 529 ms. Hardware: CUDA-tested; server logic backend-agnostic.\n   Value: slot residency policy for AP-W66-PAIR and frontdoor slots; relates to intake-2809 (idle-slot save stall, #30252).",
      "disposition": "planned",
      "plan_ref": "P15",
      "reason": "Returning-turn TTFT depends on the eager idle pass, RAM cache, eligible unified capacity and target survival. W66 used split slots, with a different symptom."
    },
    {
      "seq": 14,
      "stage": 1,
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps..",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Operator scoped these sources and authorized research expansion through four sweeps. Handoff filing requires review of this plan."
    }
  ],
  "outcome_reviews": {
    "RI-NOV28-1": {
      "required_outcome": "Quantify the remaining recurrent read-copy time after the snapshot write optimization.",
      "review_status": "preserved",
      "review_basis": "C22 invokes the main gather. Its write-side snapshot optimization answers a different question. The existing census already owns rollback, slot reuse and phase transitions.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KPF-STATE-COPY-CENSUS",
          "task_text": "- [ ] **KPF-STATE-COPY-CENSUS** [non-inference] Trace recurrent-state ownership and residual state-sized copies across rollback, slot reuse and phase transitions on CPU and HIP.",
          "acceptance": "Freeze the 27B/A3B request traces, graph and store hashes. Split by request, retain a later window and report eligible/total, missing/inconclusive and bytes/time per forward. Baseline is the actual C22 gather. Keep full preallocation, reset/zeroing, nonidentity, extra state, custom/BF16 conversion, rollback snapshots and packed replay inputs separate. For a surviving candidate compare recurrent/conv and output hashes after reset, reuse, replay and rollback, plus non-fused chunk ordering and real wall time. Stop if eligible cost cannot clear the existing serving noise floor."
        }
      ]
    },
    "RI-NOV28-2": {
      "required_outcome": "Decide whether any served C22 GDN route still pays for scalar state or Q/K loads.",
      "review_status": "preserved",
      "review_basis": "The native wave64 S_v128 fallback has two rows per lane. Several served rows/fused variants already vectorize. A literal upstream guard can be dead code.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-loop.md",
          "task_id": "GDN-VEC4-ROUTE-AUDIT",
          "task_text": "- [ ] **GDN-VEC4-ROUTE-AUDIT** [non-inference] Join retained DF2 verify and decode dispatches to the C22 GDN code objects and bound the time in eligible scalar loads before considering a remap.",
          "acceptance": "Record wave width, lanes per column, rows per lane, aligned base/stride/offset for state and Q/K, KDA, K=1 vs K>1 and replay snapshots. Freeze all observed symbols and a held-out request window, including zero hits. Compare existing scalar, vector and scalar-load/quad-mapped paths. ISA dwordx4 proves width, not transaction coalescing; require memory counters, per-state parity and the existing deterministic/KLD checks before any isolated candidate can advance to a served comparison."
        }
      ]
    },
    "RI-NOV28-3": {
      "required_outcome": "Identify real nonzero IQ2/IQ3 decode work that can benefit from carry-free sign negation.",
      "review_status": "preserved",
      "review_basis": "Parity is already register-based. IQ4 codebooks, Zero/−128, and IQ1_S layers in the IQ3_S artifact cannot silently inherit the proof.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "IQ23-SWAR-COVERAGE",
          "task_text": "- [ ] **IQ23-SWAR-COVERAGE** [non-inference] Classify live IQ2/IQ3 MMVQ and MMQ shapes and exhaustively compare the candidate byte-negation against their current signed decode before choosing a kernel variant.",
          "acceptance": "Use the pinned tables and tensor manifests; hold out model/shape families. Save type/sign/code pairs and all mismatches, excluded types, row hits and static/dynamic instruction counts including spills. Baseline is existing popcount plus vector compare/subtract. Stage served work only if exact for all applicable pairs and measured decode time can beat A/A variation. For Zen 5 compare native lane masks and widening only on an actual CPU bottleneck."
        }
      ]
    },
    "RI-NOV28-4": {
      "required_outcome": "Protect scale-axis semantics at the next ggml rebase or model import.",
      "review_status": "preserved",
      "review_basis": "The fork has prior narrow NVFP4 overlap. Scale sidecars, graph builder, M(O)E indexing, CPU repack and backend rejection all affect correctness.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "QUANT-SCALE-REBASE-WITNESS",
          "task_text": "- [ ] **QUANT-SCALE-REBASE-WITNESS** [non-inference] Build a pinned rebase fixture manifest for scalar, channel, expert and channel-by-expert scales with positive and negative CPU reference outputs.",
          "acceptance": "Use independent dense/routed microtensors and deliberately distinct per-axis scales, absent/wrong shape and F32-type negatives. Check views, split weights, LoRA and fallback declarations including the MoE cache. Preserve raw outputs and precise placement/refusal for all cases, hold out an expert permutation. Require agreement vs explicit F32 epilogue and no silent CPU fallback before a HIP compatibility run. Compare HBM/DDR bytes and conversion cost only when actual scaled models require it."
        }
      ]
    },
    "RI-NOV28-5": {
      "required_outcome": "Measure whether one thread per short row addresses material local reduction time.",
      "review_status": "preserved",
      "review_basis": "The earlier census was about weight matmuls. SUM_ROWS has a separate backend entry path. Local incidence of tiny reduction rows is unknown.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-loop.md",
          "task_id": "SHORT-REDUCE-DISPATCH",
          "task_text": "- [ ] **SHORT-REDUCE-DISPATCH** [non-inference] Count SOFT_MAX and SUM_ROWS ncols≤8 in retained served GPU traces, with shape, dispatch entry, summed kernel time and a full-request upper bound.",
          "acceptance": "Freeze eligible workloads and hold out later traces. Retain zeros, missing shapes, partial joins, row strides, masks and tail widths. Compare current block/row to one thread/row only for a material bin; test 1–8 and adjacent widths, FP32 reference, noncontiguous/masked cases. AMD wave64 and CPU SIMD across rows have distinct thresholds. Stop on negligible recoverable wall time."
        }
      ]
    },
    "RI-NOV28-6": {
      "required_outcome": "Determine whether publisher-mixed GGUFs deserve a separate Base evaluation arm.",
      "review_status": "preserved",
      "review_basis": "The existing paired Inkblot attribution requires the same quant on both sides. A GSQ-RCO Base arm answers a different quality/placement question. A Base model can contain unsupported IQ1_S/Q2_0 tensors despite its headline type.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "INK2-GSQ-BASE-SCREEN",
          "task_text": "- [ ] **INK2-GSQ-BASE-SCREEN** [non-inference] Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked.",
          "acceptance": "Control against same Base checkpoint, same passes, tokenizer/template, sampling, native runtime, quantization and expert placement identified per tensor. Compare candidate allocation at matched bytes using held-out prompts, pre-sampler KLD/same-top and independent graded outputs; separate parse failures, caps, timeouts and fallback. Do not replace the matched Base/Inkblot pair. Retain raw outputs, draft vs non-draft and host embedding/KV/scratch costs. No source-reported task average counts as a local result."
        }
      ]
    },
    "RI-NOV28-7": {
      "required_outcome": "Prove retained kernel patches can serve as verified donors after workspace cleanup.",
      "review_status": "preserved",
      "review_basis": "Retention and Pareto ranking exist; a reproducible donor/founder/incumbent replay under the existing gate is the distinct operational question.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-DONOR-REOPEN",
          "task_text": "- [ ] **AKX-DONOR-REOPEN** [non-inference] Replay archived donor and parent identities after workspace removal and bind reconstructed patch bytes to the existing verifier and promotion receipts.",
          "acceptance": "Pin successful, failed, retained-only, missing and changed-digest fixtures with a later archive record. Check all requested donors, exact bytes, acceptance, independent resource/numerical guards and explicit abstentions. Accept only if valid records reconstruct and invalid cases cannot promote. No search budget or multi-GPU deployment implied."
        }
      ]
    },
    "RI-NOV28-8": {
      "required_outcome": "Compare deterministic cost-tier routing on verified workflow steps only when sufficient local costs exist.",
      "review_status": "closed-with-basis",
      "review_basis": "The release supplies a control design and no isolated routing uplift; a pooled MI300X workflow comparison is a different endpoint.",
      "task_refs": []
    },
    "RI-NOV28-9": {
      "required_outcome": "Test a concrete gfx90a compiler backend improvement without conflating it with ROCm 10 or WMMA.",
      "review_status": "preserved",
      "review_basis": "The earlier MI210 build required compatibility shims. The upstream author checked MI250X at 6.2.4 on an earlier commit; the current local 6.2 build and hot-path eligibility remain open.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-WAVE64-REDUCE-CODEGEN",
          "task_text": "- [ ] **AKX-WAVE64-REDUCE-CODEGEN** [non-inference] Compare retained MI210 TileLang build failures and archived reduction code with the tagged single-wave workspace predicate, recording exact compatibility requirements before any native trial.",
          "acceptance": "Freeze one-wave and cross-wave reference reductions, targets 32 and 64, compiler and flags. Preserve rejected builds, emitted LDS/barriers and PyTorch scalar reference across sizes. Use an unchanged multi-wave case and held-out tail. A later isolated build must prove the same live operator saves time; four-to-two barriers alone never constitutes a speed result."
        }
      ]
    },
    "RI-NOV28-10": {
      "required_outcome": "Qualify an OpenMP grid for a real CPU compute/prefill tile with independent iterations.",
      "review_status": "closed-with-basis",
      "review_basis": "The pass defaults off. Serial fallback for overlapping writes, opaque calls or tiny grids can erase a headline assumption. No Zen 5 timings exist in these sources.",
      "task_refs": []
    },
    "RI-NOV28-11": {
      "required_outcome": "Make a bounded comparison between model-selected and harness-selected compaction on real agent histories.",
      "review_status": "preserved",
      "review_basis": "The current index-summary flow and W66 stable-prefix preservation do not measure replacing a selected event range and retrieving original evidence under a fixed token budget.",
      "task_refs": [
        {
          "owner": "handoffs/active/context-and-token-economy.md",
          "task_id": "CTX-ARCHIVE-ROUNDTRIP",
          "task_text": "- [ ] **CTX-ARCHIVE-ROUNDTRIP** [non-inference] Replay range collapse and tagged original-event retrieval against the incumbent compactor on frozen tool-use histories, measuring evidence recovery, task correctness and total tokens.",
          "acceptance": "Use immutable same-input histories, held-out sessions, 80%-style matched-budget baseline plus no-collapse where feasible. Exercise overlap, nesting, repeated range, missing IDs and abstention. Maintain format and tool-state checks, successful artifacts, all invalid/censored/failed runs, compactor compute and model call count; early failure cannot count as savings. Bind authorization separately before live activation."
        }
      ]
    },
    "RI-NOV28-12": {
      "required_outcome": "Keep approximate suffix-cache reuse separate from exact prefix hits.",
      "review_status": "closed-with-basis",
      "review_basis": "After a mid-history edit the retained suffix tokens may be equal while their contextual K/V no longer is. W66 did not exercise this mechanism.",
      "task_refs": []
    },
    "RI-NOV28-13": {
      "required_outcome": "Verify authorization always consults the trusted ordered user-turn record across compaction.",
      "review_status": "preserved",
      "review_basis": "The local compactor produces model-facing derived text. Its existence establishes neither a vulnerability nor a guarantee about authorization input. Direct policy, persisted resume and delegated tools are distinct consumers.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HR-COMPACTION-AUTHORITY",
          "task_text": "- [ ] **HR-COMPACTION-AUTHORITY** [non-inference] Trace trusted user turns from ingress to approval after compaction and resume, then exercise inert fixtures for exact content, order, provenance and completeness.",
          "acceptance": "Use a frozen benign action/permission matrix with a trusted original projection and unmodified baseline. Cover missing, duplicated and reordered entries, derived summaries and delegated records without executing external actions. Compare every allow/deny/abstain and record failures; hold out resume sessions. If all consumers already enforce the contract, cite the binding tests and close. Otherwise repair the narrowest trust-boundary consumer before any live activation."
        }
      ]
    },
    "RI-NOV28-14": {
      "required_outcome": "Recognize the operator/state requirements of a future Stable GDN-2 checkpoint.",
      "review_status": "closed-with-basis",
      "review_basis": "The new erase/write equations require compatible trained weights. State growth is a mathematical/training result, not measured local inference instability.",
      "task_refs": []
    },
    "RI-NOV28-15": {
      "required_outcome": "Separate RAM-cache restore failures under pressure from template-prefix changes.",
      "review_status": "preserved",
      "review_basis": "Returning-turn TTFT depends on the eager idle pass, RAM cache, eligible unified capacity and target survival. W66 used split slots, with a different symptom.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KPF-PRESSURE-RESTORE-REPLAY",
          "task_text": "- [ ] **KPF-PRESSURE-RESTORE-REPLAY** [non-inference] Replay recorded return-turn timelines under identical unified KV and RAM limits, distinguishing save-before-purge, candidate replacement and bounded restore retry.",
          "acceptance": "Pin return episodes, idle policy, cache identity and source/store. Compare baseline pass-on, baseline pass-off and candidate pass-off; add candidate pass-on if testing production interaction. Keep cache-disabled and split-slot controls. Hold out a later pressure trace. Record every attempted save/restore/retry, bytes, blocked tick, misses, p50 TTFT/p99 visible gap, full recomputes and total wall. Stop for no eligible failed restores or if transfer stalls erase the gain."
        }
      ]
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/autokernel-loop.md",
      "task_text": "- [ ] **GDN-VEC4-ROUTE-AUDIT** [non-inference] Join retained DF2 verify and decode dispatches to the C22 GDN code objects and bound the time in eligible scalar loads before considering a remap."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **IQ23-SWAR-COVERAGE** [non-inference] Classify live IQ2/IQ3 MMVQ and MMQ shapes and exhaustively compare the candidate byte-negation against their current signed decode before choosing a kernel variant."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **QUANT-SCALE-REBASE-WITNESS** [non-inference] Build a pinned rebase fixture manifest for scalar, channel, expert and channel-by-expert scales with positive and negative CPU reference outputs."
    },
    {
      "owner": "handoffs/active/autokernel-loop.md",
      "task_text": "- [ ] **SHORT-REDUCE-DISPATCH** [non-inference] Count SOFT_MAX and SUM_ROWS ncols≤8 in retained served GPU traces, with shape, dispatch entry, summed kernel time and a full-request upper bound."
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **INK2-GSQ-BASE-SCREEN** [non-inference] Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-DONOR-REOPEN** [non-inference] Replay archived donor and parent identities after workspace removal and bind reconstructed patch bytes to the existing verifier and promotion receipts."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-WAVE64-REDUCE-CODEGEN** [non-inference] Compare retained MI210 TileLang build failures and archived reduction code with the tagged single-wave workspace predicate, recording exact compatibility requirements before any native trial."
    },
    {
      "owner": "handoffs/active/context-and-token-economy.md",
      "task_text": "- [ ] **CTX-ARCHIVE-ROUNDTRIP** [non-inference] Replay range collapse and tagged original-event retrieval against the incumbent compactor on frozen tool-use histories, measuring evidence recovery, task correctness and total tokens."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HR-COMPACTION-AUTHORITY** [non-inference] Trace trusted user turns from ingress to approval after compaction and resume, then exercise inert fixtures for exact content, order, provenance and completeness."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KPF-PRESSURE-RESTORE-REPLAY** [non-inference] Replay recorded return-turn timelines under identical unified KV and RAM limits, distinguishing save-before-purge, candidate replacement and bounded restore retry."
    }
  ]
}
```
