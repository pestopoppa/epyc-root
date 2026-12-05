# W1-I dive: TensorLean repo (intake-3518), Constellation (intake-3533), Plato's Key (intake-3534)

lane_head d6f22d341b7830db458b517f1aaf3f8b1913129d. Repos read from disk (no code executed): TensorLean @ 8526b21, constellation @ 5215084. JSON: /mnt/raid0/llm/tmp/dive-dec05-2026/wave1_shards/wave1i.json.

## intake-3518 TensorLean repo (FULL README; tree read; proofs submodule absent from clone)
- Released: Lean 4 PTX semantics `lean/` (337,472 Lean LoC total; `lean/PtxSem` 20,053), tensor-level specs `specs/` (39 files: FA2 3, FA3 7, FA4 10, DeepGEMM 16; **no Liger specs**), proofs in a separate submodule `TensorLean.proof` (empty in clone). Run: `lake -d lean exe cache get; python3 proofs/tools/verify.py --build`. Apache-2.0. NVIDIA PTX only.
- README bug table: 72 rows (script `/mnt/raid0/llm/tmp/dive-w1i/count.py`), links to issues/PRs, **no status column**.
- Bug status, live `gh` read-only, 11 rows checked (one over the 10 budget): merged 1 (FA #3152); closed-completed 1 (FA #3165); open 9 (FA PRs #3196, #3105, #3015, #3040; DeepGEMM #477, #515, #532; Liger #1525; Triton #12226). Cannot confirm "16 merged / 45 awaiting / 11 filed" (author X post, not in any source); sample is consistent with most PRs unmerged.
- Shared/duplicated-code classes (repo evidence): 26/72 rows are 32-bit overflow, repeated across FA2/FA3/FA4/DeepGEMM/13+ Liger; combine/split-KV unwritten output (FA3 #3194, #3243; FA2 #3004, #3245); empty/zero-length inputs (FA2/3/4 #3142, #3165, #3246, #3267, #3279); varlen `seqused` ignored (FA3 #3104, #3236); all -inf row NaN (Liger #1660, FA2 #3191); 13 rows tagged data race (mostly mbarrier/tcgen05, no gfx90a analogue; LDS barrier class TileOPs #1584/#1727 does map to missing `__syncthreads`).
- Earlier press (Nov 20) quoted 38 and 25 bugs: older snapshots; restatement, not corroboration. No independent replication found.

## intake-3533 Constellation (FULL)
- Numbers are from the **Constellation README (frnsco)**, not Hazy. R@5 = 100-way **latent** retrieval: ridge-predicted Qwen3-8B L-3 state vs the L-3 state of each of the 100 test captions (`run_open_sight_test.py:L166-L190 @ 5215084`). Chance R@5 = 5%. n=100, single seed (42), SE ~5 pp. MSR-VTT R@1/5/10 = 20/56/74, shuffled R@5 5.0 (chance). AudioCaps 23/58/78, shuffled R@5 2.0. Fit set 1,200 pairs, 136-188 ms. Prose retrieval n=12. Soft-token generation is only a qualitative demo and hallucinates detail.
- "Author says fine detail is lost": not found in README/reports/code.
- Smallest EPYC probe: Dasheng-0.6B CPU forward on 1,300 AudioCaps clips + Qwen3-8B L-3 hidden states of 1,300 caption prompts (llama.cpp eval-callback or HF bf16 CPU, 48T lane) + CPU ridge (sub-second); 3 seeds, shuffled control, 100-way R@5 bar >= 40%, stop at R@5 < 15%. About 0.5-1 day, no GPU, no soft-token injection plumbing needed.

## intake-3534 Plato's Key (FULL)
Text-only LLM-to-LLM factual-recall transfer: Procrustes rotation + global scale, median 41% (self-swap 55%), 12 LLMs, 20 pairs, 8,800 facts. Contains none of the V-JEPA/Dasheng/MSR-VTT/AudioCaps numbers; "other modalities" is future work. Blog finds ridge rarely beats rotation (better 1/20, worse 11/20), whereas Constellation uses ridge.

## Applicability (principle x hardware)
| Principle | MI210 gfx90a | EPYC Zen 5 |
|---|---|---|
| Boundary/overflow/zero-length/-inf canaries (from bug table) | Directly portable as test-backend-ops cases; wave64 lockstep removes __syncwarp class; LDS barrier class applies | Same shape cases apply to CPU FA/fused ops (int vs int64 offsets) |
| Lean PTX proofs | Not portable (no GCN/CDNA semantics) | N/A |
| Closed-form ridge audio probe | CPU-side, no GPU | Fits 48T lane; ridge trivial |

## Operator-claim check
| Claim | Status | Evidence |
|---|---|---|
| 2,078 instances / 143 kernels | CONFIRMED | README; Liger specs not public |
| 1,180 proved | CONFIRMED | README (proofs not in clone) |
| 72 bugs reported | CONFIRMED | 72 rows |
| 16 merged / 45 PRs / 11 filed | NOT-FOUND-IN-SOURCE | not in repo; gh sample 1 merged, 1 closed, 9 open of 11 |
| 89/91 vs 52/91; spec 0.1-0.5x | NOT-FOUND-IN-SOURCE | paper-level (3453 verified) |
| 30.8K lines of PTX semantics | OVERTURNED | 30.8K = proof LoC; PtxSem 20,053 |
| MSR-VTT R@5 56.0 (shuffled 5.0), AudioCaps 58.0 | PARTIAL | Constellation, n=100, 100-way latent, chance 5% |
| Numbers from Hazy blog | OVERTURNED | blog has none |
| "fine detail lost" | NOT-FOUND-IN-SOURCE | grep |

## Per-claim verdicts
3518: c0 CONFIRMED, c1 PARTIAL (reported yes, status unknown), c2 CONFIRMED, c3 CONFIRMED. 3533: c0 PARTIAL, c1 PARTIAL, c2 CONFIRMED, c3 CONFIRMED. 3534: c0-c2 CONFIRMED (c2 reattributes the multimodal numbers).

## Derived actionables
| id | action | disposition | owner |
|---|---|---|---|
| D5-W1I-01 | Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (`autokernel-akx-program.md:L49 @ d6f22d3`, INF-82 `inference-research-index.md:L44 @ d6f22d3`) with ne>=2^31, num_splits==1 NaN-poison, zero-length, leading -inf, seqused-only cases | immediate | autokernel-akx-program.md#track-autokernel-cross-workload-keep-gate |
| D5-W1I-02 | CPU Dasheng+Qwen3-8B ridge R@5 probe (3 seeds, shuffled control) | monitor | speech-and-multimodal.md#track-multimodal-pipeline (INF-79; `inference-research-index.md:L22 @ d6f22d3`) |

## Dive-surfaced sources
| URL | bears_on | recommend |
|---|---|---|
| https://arxiv.org/pdf/2610.28429 (Racer) | 3518 | ingest-and-dive |
| https://github.com/TensorLean/TensorLean.proof | 3518 | decline |
| https://global.fujitsu/en-global/technology/research/article/topics/202606-photon-architecture | 3532 | ingest-and-dive |
| https://global.fujitsu/ja-jp/technology/research/article/topics/202606-photon-architecture | 3532 | ingest-and-dive |
| https://future-stack-reviews.com/fujitsu-photons-tierc/ | 3532 | ingest-and-dive (third-party critique) |

## Fujitsu PHOTON (intake-3532) retry
curl once, default UA: HTTP 429 again (body saved at sources/fujitsu_retry.html, not parsed). 2 WebSearches: no 2026-12-04 release surfaced; Fujitsu pages show PHOTON announced 2026-06-24 (EN and JA research topic pages above). Not fetched.

Artifact audit: clean
