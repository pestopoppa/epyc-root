# d03 — llama.cpp runtime PRs (#34538, #34490) + ExLlamaV3 v1.7.3

- lane_head: b804b1e970e5852ecff83e37da81f34e9f800062
- Intake: intake-3985 (llama.cpp #34538, open, head adac4d81b5ec), intake-3986 (llama.cpp #34490, open, head 6b565bed62f7), intake-3987 (ExLlamaV3 v1.7.3, cfb17699ac7a)
- Champion compared: v13.1@b50185a54 (read-only)
- Naming note: #34538 edits `src/llama-sampler.cpp` (not `llama-sampling.cpp`).

## Claim audit
| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 3985-1 | top_p drops logits < max-30 before softmax | CONFIRMED | diff: `static constexpr float LLAMA_SAMPLER_LOGIT_CUTOFF = 30.0f;` |
| 3985-2 | 262K top_p sharp 985.9→70.3 us | CONFIRMED (M3 Max only) | PR body table; uniform case only 13633→9638 us |
| 3985-3 | v13.1 lacks this | CONFIRMED | v13.1 `llama-sampler.cpp:1569-1576` runs full-vocab `softmax_impl` first; partial sort is fixed [-10,10], 128 int buckets (145-199) |
| 3986-1 | first-user exemption + prompt-end match at `n_tokens_start` | CONFIRMED | diff `is_first_user_message`, `n_tokens_start + n_last` |
| 3986-2 | 8-slot wave 2 hit rate 5/8 pre-fix | CONFIRMED (toy models) | `[147,147,147,147,147,104,147,108]` |
| 3986-3 | first-user ckpt can be evicted at small ctx-checkpoints | CONFIRMED (reviewer) | comment; deferred to follow-up |
| 3987-1..4 | sysmem QSA/DSA, sysmem n-gram emb, MLA VRAM, dynamic draft | CONFIRMED (notes) / PARTIAL (n-gram) | release body; code: `cache/qsa.py` (K/V+raw_k in `PinnedArena`, pooled in VRAM), `cache/dsa.py:99` (only compress_rate<=16), `generator/draft_confidence.py` |

## #34538 vs v13.1 (CPU, Zen 5)
- v13.1 has OPT-83 AVX-512 softmax (`llama-sampler-avx512-softmax.h`, env `LLAMA_SAMPLER_AVX512_SOFTMAX`, default OFF). PR SIMD is NEON/SSE2 only, so on Zen 5 it would be 4-lane.
- Quantification: not measurable from the PR (M3 Max/NEON). Scaling its 262K numbers: sharp-logit top_p saves ~0.9 ms/token and worst-case uniform ~4 ms/token on M3; Zen 5 unknown. Against our CPU decode steps (tens of ms), that is a ≤~4% effect and only when top_p/min_p runs without top_k. Not measured by us: treat as hypothesis.
- Win is biggest for grammar-masked (-inf) and sharp distributions (10x); smallest for realistic spread ("moderate" -33%).

## #34490 vs v13.1 server-context.cpp
- v13.1 has only `last_user_pos` (6432), checkpoint condition at 6476/6602 without first-user exemption, and `near_prompt_end` from post-batch count (6529), though budget-gated to exact offsets when `pb_iter.budget>0` (6534-6536). It also carries KPF-15 `ckpt_at` junctions and `kv_reorder` junctions the PR does not know about.
- Conclusion: same bug class likely present at np>=4 without prefill budget; masking with budget unverified. Port as idea, not patch.

## ExLlamaV3 v1.7.3 vs our MI210 stack
- Sysmem sparse-KV: host-registered mapped arena read by kernels over PCIe (Gen4 ~25 GB/s vs 1.6 TB/s HBM). Only viable for cold reads (QSA raw_k read once per 4-token block). Our 1M-2M QSA is HBM-resident → no need. `util/device_copy.py` has HIP special-casing, so ROCm is not excluded, but untested.
- "n-gram embeddings" = EXL3 trellis codec table (`ngram_codec`), not n-gram LM.
- Dynamic draft: `DraftConfidenceCalibrator` bins drafter score→observed acceptance (decay 0.995, min_count 8, burn_in 64), truncates block at cumulative confidence 0.25 (block) / 0.4 (sequential). Relevant to INF-50 DFlash2 fixed block size; handoff text grep shows no equivalent. Gain unmeasured upstream.
- Handoffs: I only grepped the four lane handoffs (very large) for key terms; no existing row covers confidence-calibrated draft truncation or first-user checkpointing.

## Tier-2b adversarial
All three are maintainer/author self-reports. #34538 is a Gemini-assisted single-file PR benchmarked on one Apple chip; #34490 flagged by upstream bot for verbose AI description, tested on tiny models; ExLlamaV3 notes have no numbers. Independent evidence: only the code itself and arithmetic (e^-30 × 262144 ≈ 2.5e-8, matching the PR claim).

## Derived-Actionables Ledger
| ID | Intake | Owner | Action | Posture |
|---|---|---|---|---|
| D03-A1 | 3985 | cpu-decode-roofline-program.md | Zen 5 microbench of #34538 vs OPT-83 at V≈248-262K; first check chain uses top_p w/o top_k | cheap-screen-now |
| D03-A2 | 3985 | cpu-decode-roofline-program.md | AVX-512 port of max-30 pre-filter | monitor (gated on A1) |
| D03-A3 | 3986 | kv-cache-program.md | np=8 shared-system-prompt replay; port first-user + n_tokens_start match if reproduced | cheap-screen-now |
| D03-A4 | 3986 | kv-cache-program.md | Track eviction follow-up PR | monitor |
| D03-A5 | 3987 | speculative-decoding.md | Screen confidence-calibrated draft truncation vs DFlash2 fixed block | cheap-screen-now |
| D03-A6 | 3987 | kv-cache-program.md | Sysmem KV offload | decline (HBM-resident, PCIe 60x slower) |
| D03-A7 | 3987 | quantization-and-low-bit.md | Mine embedding trellis handling for INF-80 | knowledge-only |

## Dive-Surfaced Sources
| URL | Settles | Intake | Rec |
|---|---|---|---|
| https://github.com/ggml-org/llama.cpp/pull/20288 | origin of `{4+n_ubatch,4}` checkpoint offsets | intake-3986 | decline |

Artifact audit: clean
