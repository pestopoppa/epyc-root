# d06-perence-engine: Perence (intake-3581) and the @selzer25 thread (intake-3582)

Dive date 2026-12-06. Lane head `5d731fe`. Blog read in full from `$S/src/perence.txt` (48,169 chars, raw_sha256 1643b0f7d731...). The thread has only the operator paste (INLINE SOURCE 2): read_depth PARTIAL, no anchors, stays stage1-unverified.

## Entry 1: perence (https://business.pcific.ai/blogs/perence)

Provenance: closed-source engine by PCIFIC (Rust host + sm_120a CUDA), single RTX 5090, author's own harness, T=0.2. No source, no repo, no independent reproduction (2 WebSearch queries, nothing; provisional). The page also contains marketing: price/cloud comparison charts built from other vendors' published ranges, "Formula 1" analogies, roadmap, ZDR positioning.

### Claim table

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | V1..V24 progression | PARTIAL | Text gives only milestones (below); 21 of 24 versions published; rest chart-only |
| 1 | Drafter + lossless verification | PARTIAL | 5-layer FP8 drafter, B=8, 4.96 ms verify, residual resample confirmed; "drafter at T=0.2" not supported; acceptance rate NOT-FOUND-IN-SOURCE |
| 2 | Graph/PDL/L2/fused HC/router | PARTIAL | All stated; L2 pinned size and launch totals NOT-FOUND-IN-SOURCE |
| 3 | Cold-L2 drafter precision | CONFIRMED (author statement) | FP8 beat 4-bit, 21 MB saved, no 4-bit us given |
| 4 | Concurrency, straggler, boot, TTFT | CONFIRMED (author-measured) | Numbers below |
| 5 | Limits / provenance | CONFIRMED | closed, 64K cap, PCIFIC-tuned |

### Version progression (exactly as in the page text)

| Version | tok/s (effective unless noted) | Lever credited |
|---|---|---|
| V1 | 198.3 (5.04 ms/tok) | first live bring-up |
| V7 | 372.3 (2.90 ms/tok) | zero-spill kernels, fused MoE preludes, split-KV FP8 attention, zero-rollback state, 0.18 ms prefix restore |
| V8 | 467.4 | on-GPU stateless stochastic verification at T=0.2, hardware PDL, ping-pong recurrent state banks, L2 pinning, fused linear-attention projections |
| V12 | 544.3 (B=8 verify 6.92 ms; lm_head 160.6 us = 93.8% of 1,792 GB/s) | same group |
| V13 | 580.2 | 16-slot batching, multi-tier volatile prefix reuse |
| V17 | raw past 1,000 | Tensor Core waves, 5-layer parallel drafter |
| V18.1 | 1,003.0 eff / 1,167.4 raw (B=8 verify 5.54 ms) | combined expert-major MoE, drafter, two Tensor Core waves, host-RAM n-gram |
| V20 | B=8 verify 4.99 ms | parallel-router zero-barrier MoE, 3.18x faster Tensor Core GQA |
| V21.1 | n/a | fused Hyper-Connections (~80 fewer launches), drafter attention 4.00x |
| V22.1 | n/a | drafter block 397.4 us (397.2 elsewhere), graphed ingest 57.0 us, FP8 drafter over 4-bit |
| V23/V24 | 1,082.9 eff / 1,246.7 raw; verify 4.96 ms; C=16 1,439.1 | drafter boot 12.0x (270.1 ms), TTFT 2.20x, lone-straggler promotion |

Others (V2-V6, V9-V11, V14-V16, V19, V21, V23) are chart-only, not in the extracted text. 5.46x = 1,082.9/198.3 (checks). Effective/raw = 0.869.

### Drafter design (what is and is not stated)
- 5 layers, FP8 weights, parallel block drafter with a vocabulary shortlist; 397.2 us per full block, 57.0 us graphed context ingest; context projection FP8 saves 21 MB.
- Second proposer: structural/n-gram drafter in host RAM, "zero per-step syscall overhead", aimed at JSON keys and tool syntax.
- Block size: verify batch B=8 ("8-word draft"). Whether that is 7 drafted + 1 bonus is not stated.
- T=0.2 is the output sampling temperature; drafter temperature NOT-FOUND-IN-SOURCE. Acceptance rate and tokens per cycle NOT-FOUND-IN-SOURCE.
- "Lossless stochastic verification": on-GPU stateless rejection sampling against the target at T=0.2; accepted prefix commits in one shot, at first rejection the GPU samples the residual distribution, so the claim is the standard speculative-sampling guarantee (same distribution as B=1 at T=0.2). No distribution test or seed-parity evidence is shown.
- Arithmetic (mine): 8 tokens per (4.96+0.40) ms caps raw near 1,490 tok/s; 1,246.7 raw implies about 6.7 tokens per cycle on its harness. Helped by n-gram on JSON/tool traffic; will not transfer to open prose.

### Launch/residency claims
- One unbroken CUDA Graph for the full 40-layer decode step plus hardware PDL (Hopper+). No PDL-on/off number.
- L2: recurrent SSM state for 40 layers pinned in "part of the 96 MiB L2" (hardware L2 persistence), to keep weight streaming from evicting it. Pinned bytes NOT-FOUND-IN-SOURCE. "Ping-pong recurrent state banks" avoid rollback copies.
- Fused HC: ~80 fewer launches (no before/after totals). Parallel-router zero-barrier MoE: B=8 verify under 5 ms. lm_head 160.6 us at 93.8% peak (implies ~270 MB read, my arithmetic).

### Cold-L2 drafter precision
V22.1: profiled the drafter right after the 40-layer verify swept L2; 4-bit weights were slower than FP8 due to unpacking cost; FP8 kept (397.2 us). No 4-bit timing published.

### Concurrency, boot, TTFT (author-measured)
C=16: 1,439.1 tok/s aggregate, 66.2 median / 106.1 mean per user, 21.55 ms p95 ITL; server TTFT p50 504.2 -> 229.0 ms, client median 3.47 s, p95 10.39 -> 6.59 s; burst wall 28.29 -> 22.03 s. C=8: wall 18.34 -> 14.64 s. Lone straggler promoted to single-stream graph: per-user mean 63.3 -> 106.1 (+68%), p95 601.1. Drafter boot 3,234.6 -> 270.1 ms; non-weight boot 706.0 ms; projected ~4-5 s cold start. Warm 55-token TTFT 32.8 ms; 4,002-token hybrid prefix restore 0.26 ms (0.02-0.36); 5,114-token 3-photo prompt 214.4 ms (~23,800 prompt tok/s effective counting cached tokens). Note aggregate 1,439 is only 1.33x the single-stream 1,083.

### Stated limitations
64K context cap (VRAM headroom, 16 slots), "laser-optimized for our own PCIFIC infrastructure", RTX 5090 "never built for heavy multi-user concurrency", coding/long-context workloads are future work, closed access (early access only), cache-restore numbers are VRAM D2D copies of static prefixes.

### Measured-by-author vs marketing
Measured: all us/ms/tok/s figures above, on PCIFIC's own harness. Marketing/modelled: "Ask PCIFIC and Safeguard comparisons modeled from our measured timings", "2x-2.5x ahead of open-source drafting", GPU price and $/hr comparisons, Groq/Cerebras comparison, roadmap to 1M context, "zero tolerance for bad inference".

### Contradicting evidence
Author's follow-up (thread, 2026-12-06 03:33 UTC): the post "made it sound too good to be true", lacked benchmarks, engine unfinished, heavily tuned for the PCIFIC stack, closed source; recommends Basalt. He also states Basalt ties single-stream (1,080 vs 1,083) and batches better (5,581 at 32 streams).

### Performance principles and MI210 / Zen 5 assessment

| Principle | MI210 (gfx90a) | Zen 5 host | Port cost |
|---|---|---|---|
| One graph replay per decode step | Works: lane is already ~100% hipGraphLaunch on np1 (speculative-decoding.md:254) and host gap 1.26%/3.48%, so np1 gain is capped | n/a | none |
| Lone-straggler promotion N->1 | Works with change; lane's open problem is reuse breaking when slot count changes (progress/2026-12-05-s1.md:46); bucket pool (Wave 28) and H2D coalesce (Wave 31A) regressed np4 (speculative-decoding.md:256) | n/a | small probe, medium if built |
| PDL | Blocked: no HIP device-side programmatic launch on ROCm 6.2 (Dec 5 dives w2a, w3a: only fusion/persistent kernels) | n/a | not budgeted |
| L2 pinning of recurrent state | Blocked/doubtful: MI210 L2 is 8 MB (operator brief; not in this page), 30 GDN layers' state likely not fitting, no known persisting-L2 control on gfx90a (unverified); needs config read and a run on the host | n/a (separate caches) | arithmetic only first |
| Fused HC (~80 launches) | Already in lane: W31C T=2..8 HC (progress:66,100), CPU HC fuse in deepseek-v41-flash-evaluation.md:361 | already integrated | none |
| Fused router / zero-barrier MoE | Lane has router gate + topksoftmax at 536.0 us/tok (8.4%) as Wave 31E (progress:8); Perence adds no mechanism detail | possible | in progress |
| Drafter precision under cold cache | Works as a measurement; lane keeps Q8_0 on quality (speculative-decoding.md:313) | CPU drafter different regime | A/B probe |
| lm_head at ~94% of peak bandwidth | Lane lm_head 390.7 us (progress:8); worth a roofline check on MI210 | check | probe |
| Hugepage warm-up of read-only table | n/a | Thread-only; lane found hugepages cost tg64 4% on expert decode (cpu-decode-roofline-program.md:160); no PLE/n-gram table in that handoff | monitor |
| NVFP4 5th-gen FP4 tensor cores | Blocked: no FP4 hardware on MI210 (lane uses its own NVFP4 packing in MoE kernels) | AVX-512 only | n/a |

### Operator "Specifically" answers
- Unbroken graph replay: lane has it for np1 already; Perence adds only N->1 tail promotion. Lane's bucket pool failed; promotion is a narrower, unmeasured variant.
- Fused HC ~80 launches vs W31C: same lever, lane has it with VGPR/occupancy data; Perence gives no per-launch detail.
- GDN state residency: Perence pins SSM state in part of a 96 MiB L2 (size unstated); MI210 L2 8 MB; fit is a host-side arithmetic question.
- Cold-cache drafter precision: Perence says FP8 > 4-bit when L2 is swept; no number; measure on gfx90a before copying.
- PLE/n-gram hugepage: only in the thread; blog has host-RAM n-gram lookups only.

## Entry 2: perencethread (inline:selzer25-perence-thread)
No retrievable artifact; no anchors.
CONFIRMED-by-blog: headline 1,083 / 198 / 24 versions, 1,439 at 16, 66 median, boot and TTFT figures, ~22 GB NVFP4, CUDA Graph + PDL, 96 MiB L2, 64K cap.
Thread-only (NOT-FOUND-IN-SOURCE in blog, effect uncertain): ~20 GB FP8 Engram table mmap'd with background 2 MiB hugepage warm-up; NVFP4 16-value/FP8-scale vs MXFP4 32-value scale blocks; 4090 would need FP8 or INT4; Basalt comparison; 32-user ~270 tok/s target; "64K sweet spot, more crumbles"; follow-up correction. Verdict: do not cite for mechanisms; cite only as author statements.

## Derived-actionables ledger
| ID | Action | Decision changed | Disposition |
|---|---|---|---|
| A1 | N->1 straggler promotion probe, counting rebuilds at slot-count drops | Whether a narrow promotion is worth building after pool failure | task |
| A2 | Cold Q8_0 vs Q4 drafter A/B on gfx90a | Keep Q8_0 drafter on speed grounds | monitor |
| A3 | Compute GDN state bytes/slot vs 8 MB L2 | Whether any L2 residency experiment exists | knowledge-only |
| A4 | Hugepage warm-up of read-only table, only if one exists | Exempt large read-only mapping from NOHUGEPAGE | monitor |
| A5 | Compare fused HC / router to W31C / W31E | none | knowledge-only |

## Dive-surfaced sources
None.

Artifact audit: clean
