# SideQuest: Model-Driven KV Cache Management for Long-Horizon Agentic Reasoning

intake-3049#record · Sweep 2. [Primary source](https://arxiv.org/abs/2602.22603v2)

## Evidence

Auxiliary inference targets stale whole tool responses; synchronization waits for the main turn. The authors report 53–71% fewer KV reads and peak-concurrency improvement in one H100 test. Frozen task quality sometimes fell; runs that fail early can appear cheap.

- KV eviction waits for the current main turn to finish. [§3.1 Synchronization](https://arxiv.org/html/2602.22603v2)
- Eviction is restricted to tool responses. [§5 Limitations](https://arxiv.org/html/2602.22603v2)

## Applicability and uncertainty

This is an alternative context-maintenance design. It supplies no correctness warrant for reusing arbitrary suffix K/V after an edit, and its H100 concurrency sweep cannot establish local single-request latency.

A context API is hardware-independent. Separate client/model call costs from server KV repair and time avoided prompt tokens on the actual device. A matching suffix after an edit can still have stale contextual K/V.

Read extent — Version 2, §§3–5 including experimental design and limitations. No local training or runtime.

## Derived actionables

**P11 · CTX-ARCHIVE-ROUNDTRIP**. Replay range collapse and tagged original-event retrieval against the incumbent compactor on frozen tool-use histories, measuring evidence recovery, task correctness and total tokens.

The current index-summary flow and W66 stable-prefix preservation do not measure replacing a selected event range and retrieving original evidence under a fixed token budget. Use immutable same-input histories, held-out sessions, 80%-style matched-budget baseline plus no-collapse where feasible. Exercise overlap, nesting, repeated range, missing IDs and abstention. Maintain format and tool-state checks, successful artifacts, all invalid/censored/failed runs, compactor compute and model call count; early failure cannot count as savings. Bind authorization separately before live activation.

Owner and inspected implementation — [context-and-token-economy](../../../handoffs/active/context-and-token-economy.md). epyc-orchestrator 59a1d469 src/graph/compaction.py::_maybe_compact_context; existing NOOA record and pinned EventManager.collapse.

**M12 · monitor**. When observed edits leave a material reusable suffix, compare full recompute, exact prefix-only reuse and approximate selective suffix repair before proposing local activation.

After a mid-history edit the retained suffix tokens may be equal while their contextual K/V no longer is. W66 did not exercise this mechanism. Freeze reversed request order and edit location, stale dependent facts, suffix lengths, matched backend, and cold-cache controls. Save per-token divergence, task acceptance, TTFT, joint wall and recomputed tokens on held-out histories. Count invalid/missing/aborted outputs. Advance only with an authorized fidelity margin and attributable wall savings.

Owner and inspected implementation — [kv-cache-program](../../../handoffs/active/kv-cache-program.md). W66 prefix evidence and C22 prompt restore; SGLang Qwen3.6-27B approximate suffix experiment.

## Sources surfaced

Expanded from [intake-3041#record](intake-3041.md).
