# Letting Models Manage Their Own Context: Where We Stand

intake-3041#record · Sweep 1. [Primary source](https://arxiv.org/abs/2611.34147)

## Evidence

NOOA lets models collapse tagged ranges and retrieve archived events. The harness comparison compacts at 80% of budget, keeping the initial and last ten events; both get a hard-window fallback. OfficeQA Pro v2 at 32K rose from 21% to 56% for GPT-6.1 Sol; Kimi used 36M vs 62M cumulative input tokens in a comparison. Adoption varies by model.

- Kimi used 41% fewer cumulative input tokens in the reported comparison. [§6 Figure 9](https://arxiv.org/html/2611.34147v1)
- The suffix-reuse prototype reduced the number of prefilled input tokens by 4–15% per request in the reported setting. [§7 Figure 13](https://arxiv.org/html/2611.34147v1)

## Applicability and uncertainty

The separate SGLang/Qwen3.6-27B experiment measures prefilled input tokens per request, not end-to-end wall time or retained exact KV. Accuracy showed no measurable change on the reported tasks. Stable tagged archive lookup, exact historical prefix retention and approximate suffix reuse have separate correctness contracts.

A context API is hardware-independent. Separate client/model call costs from server KV repair and time avoided prompt tokens on the actual device. A matching suffix after an edit can still have stale contextual K/V.

Read extent — Sections 2–9 and Figures 3–13, limits and benchmark conditions. Repo endpoint checked at 3299ed9a; canonical repo is existing intake-2280. No local reproduction.

## Derived actionables

**P11 · CTX-ARCHIVE-ROUNDTRIP**. Replay range collapse and tagged original-event retrieval against the incumbent compactor on frozen tool-use histories, measuring evidence recovery, task correctness and total tokens.

The current index-summary flow and W66 stable-prefix preservation do not measure replacing a selected event range and retrieving original evidence under a fixed token budget. Use immutable same-input histories, held-out sessions, 80%-style matched-budget baseline plus no-collapse where feasible. Exercise overlap, nesting, repeated range, missing IDs and abstention. Maintain format and tool-state checks, successful artifacts, all invalid/censored/failed runs, compactor compute and model call count; early failure cannot count as savings. Bind authorization separately before live activation.

Owner and inspected implementation — [context-and-token-economy](../../../handoffs/active/context-and-token-economy.md). epyc-orchestrator 59a1d469 src/graph/compaction.py::_maybe_compact_context; existing NOOA record and pinned EventManager.collapse.

**M12 · monitor**. When observed edits leave a material reusable suffix, compare full recompute, exact prefix-only reuse and approximate selective suffix repair before proposing local activation.

After a mid-history edit the retained suffix tokens may be equal while their contextual K/V no longer is. W66 did not exercise this mechanism. Freeze reversed request order and edit location, stale dependent facts, suffix lengths, matched backend, and cold-cache controls. Save per-token divergence, task acceptance, TTFT, joint wall and recomputed tokens on held-out histories. Count invalid/missing/aborted outputs. Advance only with an authorized fidelity margin and attributable wall savings.

Owner and inspected implementation — [kv-cache-program](../../../handoffs/active/kv-cache-program.md). W66 prefix evidence and C22 prompt restore; SGLang Qwen3.6-27B approximate suffix experiment.

## Sources surfaced

Selected companions: [intake-3049#record](intake-3049.md) — SideQuest: Model-Driven KV Cache Management for Long-Horizon Agentic Reasoning; [intake-3050#record](intake-3050.md) — Request Order Matters: Cache-History Sensitivity in Selective KV-Cache Reuse for Rolling Agents. Canonical NOOA repository is already intake-2280. Pinned endpoint reviewed in the paper dive; further repair-policy variants answer the same guarded transfer question.
