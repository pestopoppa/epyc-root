# Wave 2b: llama.cpp sibling PRs and issues

Lane HEAD: `88a8d96e2bfcee3796ed6a4d0a62b6eb9be6c262`. Snapshot retrieval 2026-12-09; results are author reports, not EPYC measurements. Inspected supplied extracted text, four PR diffs, manifest, and D03/D04 actionable rows. Issue #24055 extract omits 61 discussion items; history is partial.

## Per-claim table

| Entry | Status and verified mechanism | Evidence, limits and Stage-3 effect |
|---|---|---|
| [intake-3797](https://github.com/thelittlefireman/llama.cpp/pull/13) | Draft: wave64 halves separately normalize K and Q with readlane broadcasts. | CPU simulation passed 10,000 pairs; HIP correctness and performance pending. See W2B-A1. |
| [intake-3798](https://github.com/ggml-org/llama.cpp/pull/34106) | Merged: Apple-only mmap/munmap allocator for state blobs. | Apple M5 Max experiment reports lower footprint; this does not demonstrate Linux allocator behavior. See W2B-A2. |
| [intake-3799](https://github.com/ggml-org/llama.cpp/issues/33970) | Closed: anonymous memory can displace file-backed CPU experts under memory pressure. | Reporter retested after both PRs and still saw pressure at default budget; 4096 MiB completed 60 requests. See W2B-A3. |
| [intake-3800](https://github.com/ggml-org/llama.cpp/pull/26948) | Open: dequantizes K and V per tile, permits mixed types, gates DK at 512. | Author reports 5,141 local correctness cases and Intel-only performance; no EPYC result. See W2B-A4. |
| [intake-3801](https://github.com/ggml-org/llama.cpp/pull/31399) | Draft: equal q8_0 K/V in tiled prefill; decode route untouched. | Intel i5 3557-token, four-thread, two-repeat report is a candidate mechanism, not EPYC evidence. See W2B-A4. |
| [intake-3802](https://github.com/ggml-org/llama.cpp/issues/24055) | Open historical issue: changed or shorter prefix can leave no eligible checkpoint and force replay. | Several follow-up fixes and remaining reports exist; #25592 is a reported candidate, not established resolution. See W2B-A5. |

#13 diff assigns K to lanes 0–31 and Q to 32–63 under GCN/CDNA, then broadcasts from lanes 0/32; other targets retain baseline. Simulation is not GPU proof. #26948 uses a 512-float K temporary and supports convertible mixed types; #31399 uses V scratch for K and restricts q8_0 to equal K/V. Both change prefill routing, not evidence that #33664 is already integrated.

#34106 changes common_no_init_allocator only under __APPLE__; its combined Apple workload cannot establish Linux RSS benefit. #33970 was closed Dec 8; the Dec 9 Linux retest after #34101/#34106 still saw >30 MiB/s refaults at default cache, and the reporter accepted 4096 MiB as a workaround. Thinning reduces logical state footprint but cannot guarantee file-backed residency. #24055 reports fixes #24176/#24411, residual cases, and a later #25592 claim; absent source inspection, none proves present correctness.

## Derived-Actionables Ledger

| ID | Disposition / owner | Proposed change to Stage 3 |
|---|---|---|
| W2B-A1 | immediate candidate / D03-A2 GDN HIP fusion | Evaluate half-wave Q/K normalization after matching graph epsilon and scale; validate reduction order, GPU output and recurrent state including replay, then inspect ISA and benchmark actual baseline. Preserve current sublayer path. |
| W2B-A2 | knowledge-only / D04-A2 server checkpoints | Keep logical checkpoint bytes and Linux anonymous RSS separate; #34106 is Apple-only. Measure retention on the actual Linux allocator before intervention. |
| W2B-A3 | immediate candidate / D04-A2 server checkpoints | Add constrained-memory mmap CPU-expert replay: compare fixed default and smaller cache budgets and load-mode none with identical frozen traces, checkpoint bytes, anonymous/file RSS, available memory, faults/refaults, disk reads and request latency sampled during requests. Include a later trace, failure denominators and predeclared stop rule; establish a safe memory cap. |
| W2B-A4 | immediate candidate / D04-A1 CPU attention | Keep #33664 as main candidate; use siblings as comparative references, not stacked patches. Verify mixed and q8/q8 routing, scratch bounds and fallback beyond DK512, numerical correctness, decode unaffected, and held-out tail/mask shapes on EPYC before timing. |
| W2B-A5 | immediate candidate / D04-A2 server checkpoints | Add shortened-prefix, earlier-edit, recent-edit, invalidation and no-eligible-state restore cases; check restored state and output against full replay, retained positions and replay tokens. Inspect #25592 and #24797 before implementation. |

## Dive-Surfaced Sources List

- [https://github.com/ggml-org/llama.cpp/pull/25592](https://github.com/ggml-org/llama.cpp/pull/25592): Later commenter reports hybrid checkpoint fix; inspect actual patch and status.
- [https://github.com/ggml-org/llama.cpp/pull/24797](https://github.com/ggml-org/llama.cpp/pull/24797): Discussion identifies seq_pos_min fix; inspect patch and applicability.
- [https://github.com/ggml-org/llama.cpp/pull/34076](https://github.com/ggml-org/llama.cpp/pull/34076): GDN baseline for fork PR #13.
- [https://github.com/ggml-org/llama.cpp/pull/24176](https://github.com/ggml-org/llama.cpp/pull/24176): Reported user-message checkpoint improvement.
- [https://github.com/ggml-org/llama.cpp/pull/24411](https://github.com/ggml-org/llama.cpp/pull/24411): Reported handling of checkpoints beyond pos_next.
- [https://github.com/sbmthakur/bench/blob/3ed190bc411225659af625a0a9593a70ce88006b/experiments/llamacpp-mmap-eviction/repro.py](https://github.com/sbmthakur/bench/blob/3ed190bc411225659af625a0a9593a70ce88006b/experiments/llamacpp-mmap-eviction/repro.py): Pinned Linux mmap eviction reproduction and adjacent logs.

Artifact audit: clean — both requested artifacts generated; every ledger quote checked as an exact extracted-text substring; canonical URLs copied from manifest. No benchmark or production change performed.

Next: Stage-3 integrator incorporate W2B-A1–A5 and inspect the surfaced restore patches.
