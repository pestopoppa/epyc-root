# d06: Qwen4 MTP 1207 update and FlashHead

- Intake: intake-3697, 3698, 3699, 3704, 3705 (cross-ref intake-3431)
- Sources: https://huggingface.co/Qwen/Qwen4-35B-A3B/commit/e45bb9529f2e6c3f4c2c91984926a3e1619f296d , https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/discussions/66 , https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/blob/main/MTP/README.md , https://arxiv.org/abs/2603.14591v1 , https://embedl.com/Qwen/Qwen4-35B-A3B/ryzen-ai-max-395
- lane_head: 204d5bb540ca46a5484b8304b159790418ef9de5
- Date: 2026-12-08

## Framing questions
1. **Decision that could change:** the MTP file pinned for the Qwen4 frontdoor swap, and its draft depth.
2. **Principle that transfers:** shrink draft-head bytes without losing vocabulary coverage (clustered retrieval vs prefix trim).
3. **What could overturn the headline:** B200 acceptance not reproducing on our prompts; FlashHead gather overhead exceeding the bytes saved.

## Headline
- Our local `mtp-Qwen4-35B-A3B-Q8_0.gguf` is `665a2bdf...`, equal to ggml-org rev `d41263c49`. ggml-org `a13293c9b` (2026-12-07 18:28Z) publishes `26cf4dec...` at the same size. That this is the 1207 head is inferred from timing; its commit title is generic.
- Base shards on disk match ggml-org main sha-for-sha. No graft is needed.
- All Qwen4 MTP results we hold (d=2 optimum, p_min 0.30, top-65536) were measured on the old head.

## Verification

### intake-3697
| Claim | Verdict | Locator and evidence |
|---|---|---|
| Update touches only README and MTP shards | `CONFIRMED` | Files changed (4); tree API: shards 1-30 + config.json OIDs unchanged vs 849378c |
| Main weights unchanged, quality unaffected | `PARTIAL` | Weights confirmed unchanged by OID; quality not measured. Note text read from raw README at e45bb95 |
| Second same-titled commit c93e56b | `CONFIRMED` | README-only, one line gains "Update (2026/12/07):" |

### intake-3698
| Claim | Verdict | Locator and evidence |
|---|---|---|
| 0.87/0.49/0.16 -> 0.85/0.68/0.54; 2.51 -> 3.07 | `CONFIRMED` | Opening-post table; 1+sum of positions reproduces both means |
| +15-20% faster | `PARTIAL` | +14.9% built-in, +21.4% separate Q8_0; B200 only |
| New file leaks think/function tags | `PARTIAL` | One comment, unreproduced |

### intake-3699
| Claim | Verdict | Locator and evidence |
|---|---|---|
| Accepted length equal across quants | `CONFIRMED` | Benchmarks paragraph: 3.06-3.07 |
| Graft is sha-guarded | `PARTIAL` | README statement; script not read |
| Applies to our files | `OVERTURNED` | Unsloth files only; we serve ggml-org + separate MTP |

### intake-3704
| Claim | Verdict | Locator and evidence |
|---|---|---|
| O(cd+pbd) retrieval head | `CONFIRMED` | Sec 3.2 |
| Up to 1.75x model speedup | `PARTIAL` | Table 3/9: 1B, INT4; 1.13x at 8B |
| Accuracy preserved | `PARTIAL` | Table 9: Gemma-3-1B IFEval .55->.49, GSM8K .42->.39 |
| Public implementation | `NOT-FOUND-IN-SOURCE` | "[Redacted url due to blind review]" |

### intake-3705
| Claim | Verdict | Locator and evidence |
|---|---|---|
| MTP + FlashHead run | `OVERTURNED` | Methodology/Build: drafter is DFlash2 |
| 63.1 vs 60.9 t/s end-to-end | `CONFIRMED` | Variants table (+3.6%) |
| Accuracy unchanged | `CONFIRMED` | Methodology/Accuracy; MMLU-Pro 77.7 vs 77.5 (vendor-measured) |

## Hardware and local grounding

### MTP 1207 against INF-50 and QWEN4-35B-LINEUP-SWAP-PACKAGE-1
- Package manifest (`artifacts/operator/stack-change-qwen4-35b-lineup-swap-20261208/manifest.json` @ 204d5bb) pins the old MTP sha and old-head MTP numbers. Overwriting the file would fail its sha check, so fetch side by side.
- Expected tokens per step (B200 acceptances, not ours): n=2 2.36 -> 2.53 (+7%); n=3 2.52 -> 3.07 (+22%). The head change pays mainly at depth 3 or more.
- MI210 and Zen 5: same architecture and config, so no kernel change is needed. Both need a depth and p_min re-sweep.

### Our zero-copy top-K draft head
- Code: `src/models/qwen4exp.cpp:42-66` and `src/models/qwen35moe.cpp:10` @ 4db1a4c (`champion/llama-cpp`); `f894e8302` and compact `b89e080be` are not in `production-consolidated-v11` (32a68f07a).
- Zen 5 (epyc-root `progress/2026-12/2026-12-06-s2.md`, Chain #108; 24T Node 2, Q8_0, MTP d=2, E2E): 28.91 -> 35.00 t/s (+21.07%), acceptance 70.13% -> 66.46%. The entry's "no acceptance loss" sentence conflicts with its own -3.7 pp.
- Zen 5 48T (Chain #114, d=0): 60.39 -> 67.01 t/s (+11.0%), but p_min also differs (0.05 vs 0.30), so it is not a head-only effect.
- MI210 (`2026-12-07-s1.md` Wrap-Up #149, build d3154ebb5): K=32k/64k lost -1.5% to -26.3% on every cell; verdict keep K=0. Causes named there: -inf pad/concat, sub-view dispatch, acceptance loss at d32k. I found no MI210 re-gate of the compact path in the progress files searched.

### Direct comparison with embedl
| | Embedl FlashHead | Our top-65536 |
|---|---|---|
| Device | Ryzen AI Max+ 395 (ROCm) | Zen 5 9655 / MI210 |
| Drafter | DFlash2, up to 7 | native MTP, d=2 |
| Head scope | draft, decode, verify (lossy) | draft only (verify dense) |
| Gain, E2E | +3.6% | CPU +21.07% (24T); MI210 negative |
| Coverage | full vocabulary reachable | ids [0, K) only |

These are not like-for-like (drafter, quant, context, metric). Inferred only: from 2,048 in / 128 out and 3258 t/s prefill, Embedl's decode-side gain is about +6%.

### FlashHead port (byte model, projection, not measured)
Assumes V=248,320, d=2,048, Q8_0 head (about 2,176 B per row), b=16, c=15,520, p=512, int8 centroids.

| Head | Bytes read per draft position |
|---|---|
| Full | about 540 MB |
| Top-65536 | about 143 MB |
| FlashHead | about 32 MB centroids + 18 MB rows = 50 MB |

- **Zen 5:** int8 VNNI GEMV for centroids, then AVX-512 over probed clusters. Store the draft head cluster-contiguous so each cluster is one 35 KB stream; this costs a second head copy (about 540 MB) unless the dense head is permuted with an id map. MTP-LMHEAD-SHARE-1 puts the head near 65% of the draft step (2.4 of 3.7 ms). Linear byte scaling gives about 1.9 ms with top-64k and 1.5 ms with FlashHead, before top-p selection and gather overhead.
- **MI210:** centroid GEMV is easy in wave64. Selecting 512 of 15,520 scores nearly fills 64 KB LDS if done in one workgroup (about 62 KB of f32), so tile it. Stage 2 needs an indirect-row GEMV with 16 rows per cluster. That is more dispatches than top-K, which already lost on overhead.
- **Value:** the coverage property targets our top-K acceptance loss (d32k, novel tokens). CTXROWS recovered only part of it (MTP-DRAFTVOCAB-CTXROWS-AB-1: -2.45 pp left).

## Derived Actionables Ledger
| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-D06-1 | intake-3699 | INF-50 | probe: Download ggml-org a13293c9b mtp-Qwen4-35B-A3B-Q8_0 (26cf4dec...) under a new path; old 665a2bdf... stays. | both |
| A-D06-2 | intake-3698 | INF-50 | probe: Old vs new MTP paired: depth 2/3/4 and p_min re-sweep on MI210 and Zen 5, d1k and d32k; per-position acceptance, t/s, tool/think-tag check. | MI210 + Zen 5 |
| A-D06-3 | intake-3697 | stack-lifecycle-program | integrate: Re-pin MTP sha and MTP numbers in the Qwen4 lineup-swap package after A-D06-2 passes (operator applies). | stack |
| A-D06-4 | intake-3705 | INF-50 | probe: Re-run Zen 5 top-65536 vs full on the new head; record acceptance delta (Chain #108 shows -3.7 pp despite "no acceptance loss" text). | Zen 5 |
| A-D06-5 | intake-3704 | INF-50 | probe: Offline draft-head containment screen: FlashHead vs top-65536 vs full on captured Qwen4 MTP hidden states. | Zen 5 (offline) |
| A-D06-6 | intake-3704 | INF-50 | decline: No FlashHead on the verify head by default and no MI210 FlashHead kernel before compact top-K passes there. | MI210 + Zen 5 |

## Dive-Surfaced Sources
| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| https://huggingface.co/Qwen/Qwen4-35B-A3B/commit/c93e56b88723044caa5fb44d752795e41f7a0cc8 | intake-3697 | Whether a second MTP weight revision exists after e45bb95. Real (2026-12-08T06:25:25Z) but README-only; all safetensors identical. Settled here. Found via HF commits API, not in raw text. | `decline` |
| https://github.com/gufo-org/gufo | intake-3705 | Whether FlashHead for ROCm is public and how it lays out/gathers clusters. Only observed pointer to an AMD runtime; Embedl-specific code may not be upstream. | `ingest-and-dive` |
| https://arxiv.org/abs/2502.14856 | intake-3704 | Frequency-ranked draft vocabulary. FR-Spec already covered in the 2026-10-06 digest. | `decline` |

Artifact audit: clean
