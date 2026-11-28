# GEAK v4.3.0 release

intake-3039#record · Sweep 1. [Primary source](https://github.com/AMD-AGI/GEAK/releases/tag/v4.3.0)

## Evidence

GEAK-evo records parent/donor candidates, route decisions and costs under existing verification and promotion gates. The release also describes optional multi-GPU persistent MoE and ONNX Runtime HIP EP. The README kernel-workflow comparison bundles more than evo or routing.

- Evolution can select archived candidates as parents or donors. [GEAK-evo release section](https://github.com/AMD-AGI/GEAK/releases/tag/v4.3.0)
- GEAK provides opt-in host-side task routing and route-cost reporting. [Token-Efficient Model Routing](https://github.com/AMD-AGI/GEAK/releases/tag/v4.3.0)

## Applicability and uncertainty

The 8-GPU mega design is not a single-GPU result. Release hardware examples and ROCm defaults do not qualify gfx90a. Patch provenance, re-opening a donor and deterministic cost-bounded routing are software contracts on both devices. Preserve negative/invalid lineage separately from promotion.

Candidate archives and host routing transfer directly as designs. The release README advertises automatic device detection, ROCm 6+ and a choice of rocprof-compute, rocprofv3 or rocprof. It does not document a successful gfx90a run with the default profiler. A single MI210 needs verified gfx90a profiler events and an incumbent single-device expert path. The multi-GPU persistent design has different communication and launch costs. EPYC can host the controller without implying faster CPU inference.

Read extent — Release and pinned b22cf523 README sections, archive contract and tier_map.js decision branches; no GEAK engine run.

## Derived actionables

**P7 · AKX-DONOR-REOPEN**. Replay archived donor and parent identities after workspace removal and bind reconstructed patch bytes to the existing verifier and promotion receipts.

Retention and Pareto ranking exist; a reproducible donor/founder/incumbent replay under the existing gate is the distinct operational question. Pin successful, failed, retained-only, missing and changed-digest fixtures with a later archive record. Check all requested donors, exact bytes, acceptance, independent resource/numerical guards and explicit abstentions. Accept only if valid records reconstruct and invalid cases cannot promote. No search budget or multi-GPU deployment implied.

Owner and inspected implementation — [autokernel-akx-program](../../../handoffs/active/autokernel-akx-program.md). AKX-PARETO-RETAIN, AK-WM-3 and the immutable source-candidate archive in autokernel-loop.md.

**M8 · monitor**. When phase-labeled cost, verifier and fallback receipts exist for multiple worker tiers, replay a fixed routing map on a later batch at equal verification quality.

The release supplies a control design and no isolated routing uplift; a pooled MI300X workflow comparison is a different endpoint. Track all attempted steps, one fallback, model/turn cost and verified completions. Keep single-GPU fusion search separate from the eight-device example. No routing change until the replay demonstrates lower total cost at equal accepted outcomes.

Owner and inspected implementation — [autokernel-akx-program](../../../handoffs/active/autokernel-akx-program.md). AKX routing and GEAK e2e_workflow/routing/tier_map.js @ b22cf523.

## Sources surfaced

GEAK-evo archive and tier-map code were inspected in the parent release. KernelBench-Verified already has intake-1085.
