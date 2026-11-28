# Request Order Matters: Cache-History Sensitivity in Selective KV-Cache Reuse for Rolling Agents

intake-3050#record · Sweep 3. [Primary source](https://arxiv.org/abs/2610.05833v1)

## Evidence

An order test of rolling extraction on Qwen3-8B compared selective repair against full prefill. At a matched 5% budget, aligned document repair reduced pairwise answer variation from 69.0% to 26.1%. Fidelity is agreement with full prefill. Resetting the cache removed the significant method difference in the reported control.

- Under approximate reuse the same request can yield different responses after different cache histories. [§4.2 first paragraph](https://arxiv.org/html/2610.05833v1)
- The cache-reset comparison did not distinguish the two repair methods at statistical significance. [§6 reset control](https://arxiv.org/html/2610.05833v1)

## Applicability and uncertainty

Positive accuracy on a single chronological stream does not establish history independence. This qualifies approximate suffix reuse, not exact KV reuse of an unchanged causal prefix. No local W66 impact established.

A context API is hardware-independent. Separate client/model call costs from server KV repair and time avoided prompt tokens on the actual device. A matching suffix after an edit can still have stale contextual K/V.

Read extent — Version 1, methods, rolling workload, §4.2 and §6 reset control; no execution.

## Derived actionables

**M12 · monitor**. When observed edits leave a material reusable suffix, compare full recompute, exact prefix-only reuse and approximate selective suffix repair before proposing local activation.

After a mid-history edit the retained suffix tokens may be equal while their contextual K/V no longer is. W66 did not exercise this mechanism. Freeze reversed request order and edit location, stale dependent facts, suffix lengths, matched backend, and cold-cache controls. Save per-token divergence, task acceptance, TTFT, joint wall and recomputed tokens on held-out histories. Count invalid/missing/aborted outputs. Advance only with an authorized fidelity margin and attributable wall savings.

Owner and inspected implementation — [kv-cache-program](../../../handoffs/active/kv-cache-program.md). W66 prefix evidence and C22 prompt restore; SGLang Qwen3.6-27B approximate suffix experiment.

## Sources surfaced

Expanded from [intake-3041#record](intake-3041.md).
