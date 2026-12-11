# D06 — Auto-KForge and AMMO

Date: 2026-12-11 · lane_head: c887004f4e4e6382a29effad82190f434dd7ee1f  
Sources: intake-3884 arXiv:2612.15895v1; intake-3885 arXiv:2612.15505v1; intake-3886 amazon-science/ammo clone c1facc296afc6e86f92b90d2b66c32eb4cc5b31c. Fetched texts and selected clone files inspected from disk. Claims below establish what authors report, not independent replication.

## Claim verification — intake-3884

| Claim # | Claim | Verdict | Evidence & locator |
|---|---|---|---|
| 1 | SOL measures capability; large relative speedup implies high attainment | OVERTURNED | §3.1: matched bf16 Conv3D 4.6× but 4% SOL; GEMMs up to 70%. Appendix B uses workload FLOPs, fusion-dependent bytes and hardware peaks. |
| 2 | Correctness needs production contract | CONFIRMED | §3.2: HardTanh identity exploited input range; unstable softmax passed tolerance. Enforce dtypes, accumulation, adversarial ranges and model checks. |
| 3 | Coverage must span deployment shapes | CONFIRMED | §3.3: two decode shapes missed ragged case; all-five variant stayed fast. Capture prefill/decode, batch, depth and ragged distributions with secondary floors. |
| 4 | HIP prefill improved 20,000 to 27,000 tok/s | CONFIRMED | §3.1: author-reported MI350X, gpt-oss-120b, optimized vLLM, 4,000 prefill, 60,000 cached tokens, batch 4; 35% for this shape only. |
| 5 | Source specifies HIP PagedAttention layout, wave mapping and LDS | NOT-FOUND | §3.1/3.3 describe outcome and shape variants; no kernel code, tile dimensions, wave64 or LDS allocation disclosed. Appendix B example is B200, not MI210. |

## Claim verification — intake-3885

| Claim # | Claim | Verdict | Evidence & locator |
|---|---|---|---|
| 1 | End-to-end latency fell 1.7–35.4% on Hopper/Blackwell | CONFIRMED | Abstract and Table 1: four deployment-specific vLLM PRs open/draft at cutoff; 35.4% B300 TP1 MTP at 27k/BS1; no general transfer claim. |
| 2 | Kernel gains imply serving gains | OVERTURNED | §5.2 OP-011: 1.8× isolated, ≤0.01% exposed E2E due to overlap; OP-009 2× was serialized timing artifact. Amdahl, graph scheduling, launch/fusion and dispatch change impact. |
| 3 | Model quality follows isolated numerical agreement | OVERTURNED | §5.2: 99.8% bitwise agreement but nearly all GSM8K answers flipped after accumulated one-ULP error. |
| 4 | Promotion has four conjunctive predicates | CONFIRMED | §3: isolated correctness, full-model quality, actual production dispatch, predeclared E2E gain, plus target tree/envelope/evidence. Kernel speedup is not itself a promotion requirement. |
| 5 | Five ablation gates prove all required properties | OVERTURNED | Appendix D: kernel correctness, model quality, kernel speed, absolute and relative E2E gains; separate audit caught wrong requested mechanism, stale/mismatched baseline and post-failure reference recapture. At most five seeds/cell, nonblind audit and exclusions constrain causality. |

## Claim verification — intake-3886

| Claim # | Claim | Verdict | Evidence & locator |
|---|---|---|---|
| 1 | Open unrestricted software license | OVERTURNED | README and LICENSE.txt: CC BY-NC 4.0, with separately attributed MIT GSM8K and Apache-2.0-derived helpers. Commercial reuse needs license assessment. |
| 2 | ROCm/HIP and llama.cpp supported | NOT-FOUND | README: NVIDIA CUDA 8.0+ and Nsight; Dockerfile: NVIDIA CUDA image. Selected verifier requires CUDA graph proof and vLLM deployment artifacts. No claim of exhaustive absence elsewhere. |
| 3 | Validation is executable | CONFIRMED | Clone `ai_cli_session/_ammo_shared/scripts/verify_validation_gates.py:1547-1555,1658-1682`: checks graph evidence and recomputes Amdahl inputs; these are code checks, not proof of runtime results. |

## Hardware principles and transfer

MI210 gfx90a: calculate workload SOL as minimum of compute and byte ceilings with explicit precision, measured bandwidth, actual data movement and declared fusion; compare measured time to bound, flag physically inconsistent assumptions. Use production trace distributions across batch, context depth and ragged KV; dispatch specialized paths only when each covered shape passes floor and correctness. HIP attention design would need independently measured coalesced page/KV access, query/KV tiles, wave64 reduction and stable online softmax, 64 KB LDS budget including double buffers, registers/occupancy and tail masking; these are proposed design constraints, not paper-disclosed implementation. No FP8/FP4 hardware assumption. Estimate 2–5 engineer-days for an offline coverage/gate audit; an actual HIP implementation and tuning is roughly 2–6 engineer-weeks, uncertainty high until shape and layout are known.

Zen 5 EPYC 9655: apply the same bound/contract logic using AVX-512, cache-resident versus DDR traffic and NPS4 NUMA placement, not GPU wave or LDS mapping. E22 96-thread 539.3 GB/s is a measured host-wide reference, not a per-quarter peak or universal ceiling. Preserve stable reductions and quantify thread placement, data residency and end-to-end exposure. An independent evidence adapter is roughly 1–3 engineer-weeks; runtime integration and profiling add uncertainty. These are planning estimates, not measurements.

## Local EPYC grounding

- `handoffs/active/autokernel-loop.md:12-15 @ c887004`: continuous loops retired/parked; retained standalone work belongs to Inference Acceleration. Do not start an autonomous loop.
- `handoffs/active/autokernel-loop.md:530-535 @ c887004`: existing actual-dispatch census and wave64 short-row work demonstrate why shape, dispatch and hardware-specific parity matter; these are handoff-reported historical results, not current binary proof.
- `handoffs/active/autokernel-akx-program.md:27-35 @ c887004`: existing receipt requires stack/precision disclosure and E2E for microbenchmark wins; AKX-SOLSCORE is descriptive gap-closed versus champion, not identical to paper's SOL attainment, and is not a promotion input. BOUND-AUDIT is material.
- `handoffs/active/autokernel-akx-program.md:21 @ c887004`: E22 era fence invalidates cross-era CPU comparisons.

## Derived-actionables ledger

| ID | Owner | Draft action and acceptance / stop |
|---|---|---|
| D06-A1 | `handoffs/active/autokernel-akx-program.md` | Offline compare retained receipts to shape floors, precision/range, actual path, immutable references, matched baseline and E2E; produce missing-field fixtures or stop if already evidenced. |
| D06-A2 | `handoffs/active/autokernel-loop.md` | Draft one bounded MI210 attention smoke on observed shapes; require parity and resources before targeted backend tests and any serving run; stop if no exposed share. CPU reference uses E22 NUMA-local baseline. No loop launch or production patch. |
| D06-A3 | `handoffs/active/autokernel-akx-program.md` | Independently estimate ROCm/llama.cpp adapters for verifier concepts; assess CC BY-NC before reuse. Existing CUDA/vLLM assumptions require build, profiler, serving and evidence adapters. |

## Dive-surfaced sources

| Identifier observed | Bearing ID | Settles | Recommendation |
|---|---|---|---|
| https://github.com/TimoSaemann/precision-search-kernelbench | intake-3884 | How tolerance/precision affects benchmark wins | ingest-and-dive: directly relevant to contract checks. |
| https://github.com/amazon-science/ammo | intake-3885 | Implementation and license | decline duplicate ingestion: already intake-3886, examined here. |

Artifact audit: clean
