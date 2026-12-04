# Wave 3C: GPU memory sharing and batched speculative decoding

Lane `5c00afcea55ad5593770f39084647bcb210fd2de` · 2026-12-04 · full source texts reviewed. Both entries: **worth investigating**.

## Findings and hardware applicability

| Entry | Source findings and limits | EPYC 9655, Zen 5, AVX-512, NPS4 | MI210, gfx90a, wave64, 64 KB LDS, no FP8/FP4 MFMA |
|---|---|---|---|
| intake-3498 → 3483 | A position paper proposes on-demand physical mapping, allocator-aware reclamation and CPU swapping. A preallocated slab remapped between virtual addresses does not itself free physical HBM; compare real release and cross-process reuse. The paper does not establish ROCm/MI210 support. | Eviction competes with CPU inference for DRAM bandwidth; PCIe (~24 GB/s platform estimate) makes active-page swapping costly. | Probe installed HIP/driver VMM APIs, granularity, map/unmap, fences, cross-process sharing and physical memory accounting. Wave/LDS properties do not establish VMM feasibility. |
| intake-3499 → 3484 | Prototype masks rejected tokens; it does not evaluate ragged compaction. RTX 3090 OPT-6.7B/125M fixed batches report 2.73× at batch 1 and 1.31× at batch 32; dynamic-traffic 2.3× is versus no speculation, not compaction. The model omits prefill and assumes fixed iteration costs; algorithm says argmin while surrounding prose says highest probability. | Compare saved masked work against gather, packing and bandwidth cost at 24/48/96 threads with NUMA placement. | Measure occupancy, HBM traffic, packing and launch overhead for ragged shapes; include draft/target placement and PCIe costs. Tune speculation length empirically by batch and model. |

## Claim ledger

| Entry / index | Verdict | Scope |
|---|---|---|
| 3498 / 0 | CONFIRMED | Proposed virtual reservation and on-demand physical mapping. |
| 3498 / 1 | CONFIRMED | Cached allocator frees may not reach the system. |
| 3498 / 2 | CONFIRMED | Authors propose replacing KV management without driver changes; feasibility is not proven on MI210. |
| 3498 / 3 | CONFIRMED | CPU page swapping is proposed, not evaluated here on target hardware. |
| 3499 / 0 | CONFIRMED | Rejected suffix is masked and a correction appended. |
| 3499 / 1 | CONFIRMED | Reported fixed-batch speedups, specific to evaluation setup. |
| 3499 / 2 | CONFIRMED | Offline profiling constructs a batch-size lookup table. |
| 3499 / 3 | CONFIRMED | Reported average dynamic-traffic speedup versus no speculation. |

All confirmations concern source statements, not independent target-platform replication. The premises that physical slab remapping returns HBM to other processes and that ragged compaction outperforms masking are unsupported by these papers.

## Derived actionables

| ID | Disposition / candidate owner | Action |
|---|---|---|
| D4-WAVE3C-01 | immediate / intake-3483 | Prepare bounded HIP VMM capability and reclamation smoke: compare fixed slab remapping with physical release and demand allocation; record usable HBM across processes, latency, fragmentation, fencing and correctness. Stop on unsupported API or sharing. |
| D4-WAVE3C-02 | immediate / intake-3484 | Prepare matched mask-versus-ragged benchmark and batch/draft-length grid with no-spec baseline, output correctness, acceptance distribution, per-stage latency and held-out traffic; stop on resolved effect or futility. |

## Dive-surfaced sources

| Source | Bears on | Recommendation | Purpose |
|---|---|---|---|
| https://github.com/ovg-project | intake-3483 | ingest-and-dive | Inspect implementation and actual ROCm portability. |
| https://arxiv.org/abs/2302.01318 | intake-3484 | ingest-and-dive | Establish speculative sampling correctness controls. |

Eight anchors verified with `check_quote.py`: all found and numeric checks true. No target code, driver capability, performance, or implementation commit was independently inspected.

Artifact audit: clean
