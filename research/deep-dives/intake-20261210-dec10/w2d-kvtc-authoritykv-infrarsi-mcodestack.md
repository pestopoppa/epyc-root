# Stage-1+2 w2d: KVTC, AuthorityKV repo, InfraRSI, mcode-stack

lane_head: `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969`. Static reading of captured text and cloned code; nothing was built, run or benchmarked. Results below are the authors' unless marked otherwise.

## Claim verification

### intake-3864: KV Cache Transform Coding for Compact Storage in LLM Inference
Source: https://arxiv.org/html/2511.01815v2. Verdict: `worth_investigating`. Read depth: TARGETED.

Claims anchored in the captured text (author statements, not reproduced):
1. kvtc is a storage-side transform coder (PCA decorrelation, adaptive quantization, entropy coding) with brief calibration and unchanged model weights.
2. The authors report up to 20x compression versus 16-bit while maintaining reasoning and long-context accuracy, and 40x or more for specific use cases.
3. Compression is storage/transfer only: decoding runs on fully decompressed KV caches.
4. At 8K context on an H100, kvtc 16x decompression can cut TTFT up to 8x versus recomputing the KV cache.

Results: Table 5 (H100, Mistral NeMo 12B, Transformers): BS8x8K compress 379 ms / decompress 267 ms; BS2x16K 194/143 ms; TTFT 380 vs 3098 ms and 208 vs 1780 ms recompute. Llama 3.3 70B split over 4 GPUs: MATH-500 drops 1.2 pp at 10x and 3.0 pp at 20x.

Corrections and limits:
- The transform is PCA (SVD of calibration data), not DCT.
- No CPU codec timing was found in the sections read; latency is H100 only, so CPU/MI210 decode speed is UNVERIFIED.
- Ratios are against 16-bit KV and exclude the uncompressed window/sinks. Against our q4_0 KV (~4.5 bits/value) 20x would be roughly 5-6x: our arithmetic, not measured.

Not comparable with S2-GO page-mean INT4 (168 B/row vs 512 B BF16 K rows, ~3x, random-access, in-attention): kvtc is a sequential storage codec needing full decompression. It competes with KV save/restore and offload, not with Lux pooling.

### intake-3865: AuthorityKV repository: authority-aware KV-cache compression
Source: https://github.com/XingjianZhang-dev/AuthorityKV (code `ab87db48c15af0ace1f76a1813b034cce6317cf8`). Verdict: `adopt_patterns`. Read depth: FULL.

Claims anchored in the captured text (author statements, not reproduced):
1. AuthorityKV is a training-free tier ordering that plugs into a score-based compressor at unchanged budget: protected, eligible, demoted, then original score.
2. The authority-mask interface is a wrapper taking protected and excluded token-index lists plus a strict protected-budget flag.
3. The token indices are meant to come from orchestrator role and provenance metadata.
4. Project code and IH-CacheBench are released under Apache-2.0.

Results: README: reversals of 7,200: official 2,055; roles+provenance 176; +sentence detector 52; +marked spans 0 (not reproduced here).

Corrections and limits:
- Static code read only; the 91 tests and experiments were not run.
- Out-of-range and negative indices are silently dropped (_valid_indices / __post_init__): a tokenizer-offset error would fail open. A port should fail closed and check audit counts.
- Kept tokens are gathered in topk (score) order, not position order; a llama.cpp or pooling port must sort indices.
- One index list is applied to all heads and batch rows: single-sequence use only.
- The wrapper requires a KVPress ScorerPress (HF forward hooks). It does not drop into INF-59 pooled/learned KV or llama.cpp; the ~30-line priority rule is what is reusable.
- The 0-reversal result needs externally marked spans.

Prior d07 (paper) already proposes d07-a1/a3; this audit only refines them.

### intake-3866: InfraRSI: Harnessing Recursive Self-Improvement for Training Infrastructure
Source: https://arxiv.org/html/2611.11558v1. Verdict: `adopt_patterns`. Read depth: TARGETED.

Claims anchored in the captured text (author statements, not reproduced):
1. Promoted candidates get an independent back-to-back re-run against the reference on the same GPU allocation.
2. Only observations that pass invariants, numerical tolerances and paired noise gates are written back to the experience bank.
3. On Qwen3.5-9B (8x H100), cross-SKU experience improved final speedup from 1.70x to 1.82x.
4. Offline re-judging of 1,212 stored executions rejects 400, including 39 that only the numerical layer catches.

Results: 1.83x geometric-mean speedup over four training workloads (author claim). Table 5: cold start 1.70x, all eligible packs 1.70x, cross-SKU 1.82x.

Corrections and limits:
- Table 5: using ALL eligible packs gives 1.70x, same as cold start; only the cross-SKU filtered arm reaches 1.82x. One workload, no repeats reported in the passages read.
- GitHub repo not audited.
- Not evidence that an experience bank helps skill admission; the domain is training-throughput tuning.

Adds over EVL-14: noise-calibrated promotion, independent confirmation, verified-only write-back. EVL-14 already has retain-original, partition guards, tau sensitivity.

### intake-3867: MiniMax-AI/mcode-stack
Source: https://github.com/MiniMax-AI/mcode-stack (code `0db1b4fb3b6270e173080d87b72c28516b299ddd`). Verdict: `adopt_patterns`. Read depth: TARGETED.

Claims anchored in the captured text (author statements, not reproduced):
1. mcode-stack publishes the workflows and skills the MiniMax Code team uses, as installable open source.
2. Each piece is a SKILL.md skill or checklist.
3. The skills are designed to install straight into MiniMax Code.

Results: none reported.

Corrections and limits:
- The portable prefix-cache content is a prose audit checklist (context-tax-audit), not a runtime prefix-stability tool.
- Root LICENSE is MIT, but ronny engineering-* skills are adapted from Google eng-practices under CC-BY 3.0 (stacks/ronny/NOTICE.md); keep attribution.

Sampled notes/05 and the long-command, context-tax, long-session, tool-budget, harness-experiment skills; CI review code not audited.

## Comparisons

- KVTC vs S2-GO page-mean INT4 / Lux: S2-GO (offline, `EIR@d8f16d990`) is 168 B/row against 176 B/row chronological block-mean, with 69.4% lower KLD (rot=False). It changes what attention reads. KVTC changes how a cache is stored, so its ratios do not rank against these.
- EVL-14 vs InfraRSI: our gate (`epyc-orchestrator@b79e4975`) has target/historical/cluster-adjacent partitions, fixed tau, tau sweep and retain-original. It lacks a noise-calibrated threshold and independent confirmation. Its failure list ignores a target-partition regression.
- AuthorityKV reuse: interface is `AuthorityAwarePress(base_press, compression_ratio, protected_token_indices, excluded_token_indices, strict_protected_budget)`. Orchestrator compaction can reuse the pattern (trusted provenance to spans to tiers), not the class.

## Derived-actionables ledger

Proposals only; no handoffs were edited.

| ID | Owner | Source | Action |
|---|---|---|---|
| w2d-a1 | INF-59 | intake-3865 | Refine d07-a1 (no new box): port only the tier-then-score rule; fail closed on out-of-range/missing authority indices, sort kept indices by position, record protected_kept_fraction per layer. Apache-2.0 allows reuse with notice. |
| w2d-a2 | EVL-14 | intake-3866 | Add to the skill admission gate: independent confirmation replay before admission, tau checked against a measured A/A noise floor, and write skill/experience records only for verified results. Also confirm the caller requires target improvement: evaluate_partitioned_regression_gate (epyc-orchestrator@b79e4975) records target delta but never fails on it. |
| w2d-a3 | RTG-08 | intake-3867 | One-off non-inference audit of our request assembly with the context-tax-audit checklist (volatile fields in stable prefix, rewritten history, precision); optionally long-command-check for the shell/background path. No plugin install. |
| w2d-a4 | INF-59 | intake-3864 | DEFER (no build): kvtc is relevant only if KV save/restore or offload bytes become a measured bottleneck; then screen offline PCA+DP coding of captured 27B KV against raw q4_0, including CPU decode time. |

## Surfaced sources

- https://github.com/TokenRhythm/InfraRSI (intake-3866): InfraRSI code; not audited
- https://github.com/agentara/skills (intake-3867): origin of engineering-* skills; not audited
- https://github.com/NVIDIA/kvpress (intake-3865): pinned compressor dependency (6d965557); not audited

Artifact audit: clean
