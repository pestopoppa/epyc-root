# d11 — Splice Editor, content recycling, CD-OPD, Colab resource note, phase temperature

- **Intake IDs:** intake-3723, 3724, 3727, 3728, 3729, 3732 (re-encounter: 3634)
- **Sources:** https://arxiv.org/abs/2612.09699v1 · https://arxiv.org/abs/2612.09298v1 · https://arxiv.org/abs/2612.08461v1 · https://one.google.com/about/google-ai-plans/ · https://flaviocopes.com/google-ai-ultra-gpus/ · inline:operator-paste-2026-12-08-raspy135-phase-temperature-article
- **lane_head:** `204d5bb540ca46a5484b8304b159790418ef9de5` · **date:** 2026-12-08
- **Read depth:** 3723, 3724, 3729, 3732 full text; 3727 main body plus targeted appendix passages (PARTIAL); 3728 targeted passages of the plan page (PARTIAL).

## Framing questions

1. **What decision could change?** Whether INF-50 adds a source-anchored cursor drafter for whole-file edits, and whether drafter choice should be per request rather than per role.
2. **What transfers to MI210 / Zen 5?** A copy drafter's value is set by the cost of a wide verify pass against the incumbent drafter. That crossover differs per device and must be re-fit.
3. **What could overturn the headline?** A tuned n-gram baseline (3723), a request-class prior doing the probe's job (3724), and noisy 2-sample causal labels with mostly single-seed baselines (3727).

## Verification tables

### intake-3723 Splice Editor
| Claim | Verdict | Locator and evidence |
|---|---|---|
| Cursor + re-alignment + floor preserves the output distribution | CONFIRMED (paper's proof; not re-derived) | §2, Prop. 1, App. A. Holds in exact arithmetic only |
| Up to 3.9× faster, identical outputs | CONFIRMED, narrowed | §5.2 Table 3: greedy, fp32, HF Transformers, 1.5–7B, short files |
| Large gain over copy drafting | PARTIAL | §5.1: over tuned n-gram+ only 1.02× (typical), 1.07× (repetitive), 1.22× (constructed) per single request; rollouts 1.23×, CI 0.997–1.52. Table 2 (separate set): 1.10–2.57× |
| The cursor alone is a win | OVERTURNED by own ablation | Table 1: cursor alone 0.57× standard on rollouts; the floor is what makes it work |
| Training lifts accuracy 16%→41% | PARTIAL | App. D: SFT start already 38.3%, Splice Training 41.3%, matched SFT 42.4% (greedy). RL adds little under greedy |
| Agent finishes 3.4× sooner | CONFIRMED, narrowed | §5.4 Table 5: against the untrained editor (partial log). No-editor baseline run 33.4 min vs 11.8 min; matched SFT 14.0 min |

### intake-3724 Content recycling
| Claim | Verdict | Locator and evidence |
|---|---|---|
| Per-call copy rate 8–91%, bimodal | CONFIRMED (as reported) | 800 tasks, 15,296 calls; trace release is promised, not observed |
| Linear probe predicts copy rate before token 1 | CONFIRMED | R² 0.71, right side of c* on 89%; R² falls to 0.41 with template fixed |
| Routing beats fixed drafters | CONFIRMED (replay) | Table 3: routed 1.70×, suffix 1.30×, head 1.33×, role×template 1.35×, observe-8 1.41×, oracle 1.76× |
| 17.0–23.8% E2E cut at equivalent quality | PARTIAL | Bundles KV blending with routing. All seven quality deltas negative; 2.4% supervisor decision flips at ε=0.12 |
| Gate-layer choice is not delicate | PARTIAL | App. C sweeps layers 16–40; App. F deploys layer 5, outside that range |
| c* is portable | NOT claimed; the opposite | c* 0.52 → 0.57 under load → 0.61 on H100-class hardware |

### intake-3727 CD-OPD
| Claim | Verdict | Locator and evidence |
|---|---|---|
| Math Avg@16 27.7→34.4, code pass@1 52.9→58.2 vs full OPD | CONFIRMED (as reported) | Abstract, Tables 1–2; Qwen3-1.7B student, Qwen3-8B teacher |
| 0.49× teacher tokens, 0.73× FLOPs, calibration charged | CONFIRMED (as reported) | App. Table 10: 61.5 h vs 82.4 h on one A100 40 GB |
| Selector finds the causal root | PARTIAL | §5.4: Spearman 0.47, top-1 agreement 56.8%; only 45.3% of trajectories produce an update |
| Robust gain over the strongest alternative | PARTIAL | +1.8 pp over TRD, three seeds; broad baseline matrix and budget-matched rows are single-seed. No code URL seen in the fetched text |

**Against Dec 7 DWC (intake-3645) and STOP-D (intake-3648)** (compared from their index records; not re-read): the three cut different costs. DWC restricts the vocabulary and trains on rollout windows. STOP-D truncates randomly and reweights so the full-OPD gradient is kept in expectation. CD-OPD still generates full rollouts and deliberately changes the objective to one step per failed trajectory, paying for counterfactual rollouts to choose it. It is not a drop-in speed-up of the other two, and no head-to-head was seen.

### intake-3728 / 3729 Colab resource note
| Claim | Verdict | Locator and evidence |
|---|---|---|
| Colab units by tier | PARTIAL (page conflicts with itself) | 3728 comparison table: 50 / 200 / 1,000 / 2,000 per month; its Ultra card says 2,000 next to the $40 credit |
| Both Ultra tiers include 2,000 units | PARTIAL, contested | 3729 says yes; 3728 table gives the third (20 TB) tier 1,000. Check at checkout |
| Cloud credits $10 / $40 / $100 | CONFIRMED | 3728 table and 3729 agree |
| G4 96 GB burns ~9–11 units/h (~180–220 h per 2,000) | PARTIAL | 3729 only; approximate. Its own T4 reading (1.24/h) is below its T4 range (1.5–2.0) |
| "10 days uninterrupted" | OVERTURNED | 3729: 24 h session cap; 10 units/h gives 200 h = 8.3 days |

**Status: resource note only, not a plan.** Training is blocked by the 2026-11-24 no-training-until-kernel-parity ruling (as given in the assignment; I did not locate its text by grep), and `HARNESS-ADAPTER-LOCAL-PILOT-1` returned NO_GO (−8.00 pp, CI [−14.67, −1.33]; `handoffs/active/harness-program.md:468-477` @204d5bb).

### intake-3732 @raspy135 phase-split temperature (inline, unverified)
| Claim | Verdict | Locator and evidence |
|---|---|---|
| Article explains why the switch tames quantization noise | NOT-FOUND-IN-SOURCE | Title only; body unread |
| Qwen4 peaks at think temperature 0.93, then 0.6 | PARTIAL (author claim) | Self-reply, no data |
| Local evidence | DROP | `HARNESS-QWEN4-PHASE-SAMPLER-ARM-1` closed DROP on CPU 2×24T and MI210 (`harness-program.md:217-219` @204d5bb) |

## Hardware and local codebase grounding

### Copy drafting (3723, 3724)
Code read at `llama.cpp` @32a68f07a (production-consolidated-v11) and `epyc-orchestrator` @ab2f9aa3.

- **Drafters present:** n-gram family plus model drafters (`common/common.h:170-181`). `suffix-v5` is only on `experimental/cpu-lane-spec-suffix-v5-portable-20261207` @3b49d5b12 (`common/common.h:182`).
- **What Splice adds:** a cursor into a designated source, re-alignment only at or after it, and tentative jumps (floor C). I did not audit suffix-v5's match rule against these.
- **Local baselines** (`speculative-decoding.md:174-180`, Qwen4-35B-A3B Q8_0, multi-turn C++ edits, greedy):
  - Zen 5 48T, tok/s: none 23.48, MTP d=2 39.10, ngram-simple d=16 95.47, suffix-v5 d=16 108.38.
  - MI210, tok/s (4 prompts): MTP 180.00, ngram-simple 155.58, none 139.73, suffix-v5 129.26.
- **MI210:** copy drafting already loses to MTP on this set. `ngram-mod` ahead of DFlash2 lost 3.61% (`speculative-decoding.md:127`). Variable draft length cost 53% through a HIP-graph cliff on the MTP profile (`epyc-orchestrator src/routing/gpu_concurrency_admission.py:331-332`), so copy drafts that shorten at edit boundaries need fixed-width handling. Hybrid recurrent state also makes long rejected drafts dearer than in the paper's dense models.
- **Zen 5:** the favourable target. Bandwidth-bound decode makes one wide verify much cheaper than many one-token passes. Paper-reported increments over tuned n-gram are small on ordinary files, so test on repetitive files too.
- **Cheap test:** under greedy decoding with lossless drafting, tokens per pass for any copy drafter can be computed offline from (source, final output). No inference is needed to screen the cursor rule. It does not give wall-clock.
- **UFH-01:** the orchestrator's loop-halt path already asks for a full-file `file_write_safe` rewrite (`src/graph/helpers.py:1839`). I did not measure how often frontdoor coding rewrites whole files.

### Per-call drafter choice (3724)
- The server builds one drafter chain at startup (`tools/server/server-context.cpp:1928`). The chain takes the first non-empty draft. That is priority, not routing.
- A per-request `speculative.type` field exists (`tools/server/server-schema.cpp:299-303`), but I found no reader of the per-task value in `server-context.cpp` or in the draft params (`common/speculative.h:42`). Treat per-request drafter selection as not implemented until a test shows otherwise.
- Per-request `speculative.n_max` does work, including 0 (`server-context.cpp:850-863`), and the orchestrator already sends it (`src/backends/llama_server.py:161-164`).
- Registry policy is one drafter per role, no n-gram composition (`speculative-decoding.md:89`). Routing would need an operator change to that.
- The probe needs a hidden-state read at a chosen layer. Start with request class (the harness knows when it asks for a rewrite); the paper's static prior got 1.35× against the probe's 1.70×, so this is a weaker first step.
- **KV repair (attention × deviation):** recompute-by-product is portable arithmetic on both devices, but the reuse is approximate, and position-shifted reuse does not apply to recurrent state in our hybrids.

### CD-OPD (3727)
- **MI210:** teacher scoring, LoRA updates and bf16 are portable; nothing needs FP8/FP4. 64 GB covers the paper's 40 GB-class run.
- **Zen 5:** counterfactual rollouts are batched generation and the float64 SVD is trivial on CPU. Backward passes are the weak part.
- **Transferable without training:** shared-noise paired continuation after one-step repair, as a diagnostic for which step sank a harness trace.

## Derived Actionables Ledger

| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-D11-1 | 3723 | INF-50 | Probe: offline greedy replay of cursor+floor vs suffix-v5 vs tuned ngram-simple on frozen whole-file edits, including repetitive files. Build a live arm only if it needs ≥5% fewer passes than the best incumbent | Zen 5 first; MI210 only if it also beats MTP in replay |
| A-D11-2 | 3723 | UFH-01 | Monitor: delegated whole-file editor tool; Splice Training declined (no-training ruling) | both |
| A-D11-3 | 3724 | INF-50 | Probe: zero-inference copy-rate census (spans ≥4 tokens) of orchestrator traces by role | both |
| A-D11-4 | 3724 | INF-50 | Monitor: per-request drafter mask, only if the census shows a role mixing both modes; re-fit c* per device | Zen 5 |
| A-D11-5 | 3724 | INF-50 | Decline: approximate KV blending and Plan–Fanout–Patch for now | both |
| A-D11-6 | 3727 | UFH-01 | Decline training; keep as a future OPD candidate beside DWC/STOP-D | MI210 |
| A-D11-7 | 3728, 3729 | UFH-01 | Monitor: resource note only; tier units unresolved | cloud (CUDA; no gfx90a transfer) |
| A-D11-8 | 3732, 3634 | UFH-01 | Decline: no new evidence | both |

## Dive-Surfaced Sources

| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| arXiv:2505.15141 (BanditSpec) | 3724 | Whether online drafter choice from acceptances avoids needing a hidden-state probe | ingest-and-dive |
| arXiv:2411.04975 (SuffixDecoding) | 3724 | Baseline algorithm; already in the index | decline |
| arXiv:2503.01840 (EAGLE-3) | 3724 | Already in the index | decline |
| https://github.com/langchain-ai/open_deep_research | 3724 | Workload reproduction; not needed for a census of our own traces | decline |
| arXiv:2606.08432 (TRD) | 3727 | Strongest CD-OPD competitor; moot while training is blocked | decline |
| arXiv:2605.10889 (Unmasking OPD) | 3727 | Already mentioned in the index | decline |

Artifact audit: clean
