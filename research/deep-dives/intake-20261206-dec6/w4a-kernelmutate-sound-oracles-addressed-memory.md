# Dive w4a: KernelMutate, numoracle (sound test oracles), addressed-memory writability (2026-12-06)

Lane context cited at `5d731fe`. JSON: out/kernelmutate.json, out/soundoracles.json, out/addrmem.json. All three read from arXiv HTML v1. Not run; nothing here was measured on MI210 or Zen 5.

## 1. kernelmutate - KernelMutate (arXiv 2611.15441v1; Li, Song, Xie, Ji, Qi, Yang, Xie; Southeast Univ / UT Dallas / Fudan / PKU) - FULL except unrendered Appendix A.5

| # | Claim | Verdict | Evidence |
|---|-------|---------|----------|
| 0 | An empirical validation-reliability study on 838 CUDA candidates and 1,646 controlled probes; yield is not recall | CONFIRMED, narrowed | Sec 5.1; Stage-1 "mutation-guided validation" overstates tool-ness |
| 1 | 5-draw anchor accepts 548; full suite adds native witnesses for 136 and dtype-only for 362; IID-32 gains 2 net (179 vs 177), value 289, boundary 309 | CONFIRMED | Tables 4, 5 |
| 2 | 539 anchor kills, 77 witnessed survivors (12.5% of 616 established non-equivalent), 450 unresolved | CONFIRMED | Table 10; 12.5% is over an expanded domain |
| 3 | 16 operators in 4 families; tolerances are policy, not bounds | PARTIAL | Names unreadable except reduction_reorder (NOT-FOUND-IN-SOURCE for the rest) |
| 4 | Directed plan matches the full suite's 692 at 26.1% lower charged cost | CONFIRMED, narrowed | Authors: does not isolate guidance; masking the unsupported template loses 2/692 |
| 5 | CUDA only (A800, RTX 4090), nonrandom corpus | CONFIRMED | Sec 5.1, Threats |

Anchors in the JSON. Source-quarantine: no excerpt longer than a sentence is reproduced here.

### Principles and hardware assessment

| Principle | MI210 gfx90a | Zen 5 |
|---|---|---|
| Structured value policies catch what repeated IID draws cannot (179 vs 289/309) | Works; test inputs only, no CUDA dependence; port cost: a generator of about 21 policies | Works, same |
| Bounded witness search per surviving mutant (32 screening, 103 enhanced); unresolved kept out of denominators | Works; our cases cost seconds (champion 211 cases in 4 s, `autokernel-akx-program.md:L52 @ 5d731fe`) | Works; mutant rebuilds cost tens of seconds, keep the set small |
| Label which contract a pass/fail speaks for (native vs added dtype) | Works (tier label in receipt) | Works |
| Post-call input-state comparison (in-place mutation) | Works; hash input buffers | Works |
| Offline fault-to-test map ranking | Not worth it for 10-20 mutants; its causal value is weak (2/692) | Same |

### Answers
Q1 (operators/tolerance): NO new concrete operator list (names unreadable) and NO tolerance rule (its 1e-4 / 1e-2 are "acceptance policies, not universal numerical error bounds"). It ADDS to w3a only the survivor-handling protocol and the evidence that IID excitation is nearly worthless relative to structured values.

## 2. soundoracles - numoracle (arXiv 2610.38983v1; Xinyi Shi, Duke; header says PACMPL OOPSLA 2027, acceptance not verified) - FULL except appendices

| # | Claim | Verdict | Evidence |
|---|-------|---------|----------|
| 0 | Per-element acceptance region from a float64 shadow with precision plan; bound scales with sum of term magnitudes, not result | CONFIRMED | Sec 3.4, 4.4, 4.6, Table 1 |
| 1 | 13 Triton ops, RTX PRO 6000 + A100: 0 false alarms (3,960 correct, 30,000 variant runs); 116/124 mutants vs 59-83 fixed | CONFIRMED | Tables 3, 5; exploratory McNemar |
| 2 | Tuned and percentile tolerances cannot match it without hindsight (31/53 at <=1% FA vs 50; 29-30% FA under shift) | CONFIRMED | Table 6, Table 4; hindsight tolerance kills 52 (p=0.62) |
| 3 | Soundness is model-conditional; truncating tensor-core accumulators need calibration (b=16 sm_120, b=8 sm_80); subnormal flush is outside the model | CONFIRMED, narrowed | Sec 3.3, 6.2 |
| 4 | Single-run limit; remaining misses need degenerate rows or per-row outputs | CONFIRMED | Prop 5.6, Sec 7.3 |
| 5 | Check cost 29-127x kernel; CUDA/Triton only; no integer-dot quantized subject | CONFIRMED, narrowed | Sec 7.6, 7.1 |

### The arithmetic behind a sound tolerance (what it gives us)
Bound for a reduction of n terms in accumulator unit u: error <= u e^{nu} (S + n eta) with S = sum of |term| (any summation order, no zero-mean assumption; Sec 4.4 eq. 4). With zero-mean rounding the combined random part scales like sqrt(n), but the paper's fixed-input mode (worst-case) is 2.2-4.4x wider on deep references and is the one that removes A1. A truncating accumulator charges (K + 2 ceil(K/b)) 2u S. Quantizers charge half the grid spacing per element. A fixed rtol vs |result| fails under cancellation because the legal error grows with S while |v| can be tiny.

Derived for our kernels (my arithmetic from the paper's rule, not measured; labelled derived):
- Zen 5 VNNI Q8_0 x Q8_1: int8 dot into int32 is exact (32 products of at most 127*127 per block). Remaining error: the per-block scale product and fp32 accumulation across K/32 blocks. For K=4096: about (128+2) * 2^-24 = 7.7e-6 of S worst case. Q4_K/IQ4 same structure, but the dmin*min*sum(a) term makes cancellation common, so S must include it.
- MI210 fp16 MFMA (fp32 accumulator): same form with u32, plus (a) is the accumulator truncating and with what b on gfx90a (NOT-FOUND-IN-SOURCE; one-minute calibration), (b) fp16/bf16 inputs below 2^-14 can be flushed (subnormal flush outside numoracle's model; w3d records the MI200 behaviour), adding a deterministic charge.
- Consequence: the policy gates are about 3-4 orders looser than a sound op-level bound. KLD <= 0.003 nats is a model-quality policy (rough rule: KLD about half the variance of logit error, so 0.003 tolerates logit rms near 0.08; back-of-envelope, derived) and cannot see an extra rounding to fp16 of a partial sum. That is not a defect of that gate; it means op-level faults of M2/M3/M4 type are invisible to it by design and must be caught at the op tier.

### Principles and hardware assessment

| Principle | MI210 | Zen 5 |
|---|---|---|
| Bound proportional to sum|terms| and accumulation length, per element | Works; closed form on host in float64, no new dependency | Works |
| One-minute calibration of accumulator truncation (K sweep on same-sign inputs) | Works with change: HIP microbenchmark, about 50 lines; result unknown for gfx90a | N/A (VNNI int32 exact; fp32 FMA is round-to-nearest) |
| Flush-to-zero charge for fp16/bf16 inputs | Works with change: needed because MI200 MFMA flushes denormals (per w3d) | N/A |
| Rounding-interval check at the output grid (catches truncating stores) | Works for fp16 outputs | Works |
| Fault input families: degenerate rows, large offset, magnitude spread, per-row outputs | Works | Works |
| The tool itself (Python, Triton, CUDA calibrations, 83x check time) | Port not needed for the cheap adoption; full port moderate | Same |

### Answers
Q1 ADDED versus w3a: (1) M1-M7 are the numeric operators w3a lacks (drop fp32 upcast, extra rounding to input dtype, fp32 accumulator downgrade, truncating store, misplaced epsilon, tail mask shift, constant in low precision); mapped to ours: M2 round the partial sum to fp16, M3 fp16 accumulation in the GEMV, M4 truncating store, M6 tail-mask shift on non-aligned K, M7 keep the block scale in fp16; M1/M5 only if a norm op is touched. (2) Metric dilution: a global NMSE hides a one-column M6 fault; the numeric tier should be per-element. (3) Vacuity generalises: zeros/constant output (W3A-02) is the extreme of a scale sweep; add a log-uniform magnitude family and a large-offset family because "a fixed atol is then blind to relative errors of any size" holds under shrinking magnitudes. (4) The sound tolerance rule above. (5) Lower-bound on cost: adoption needs a float64 shadow dot and |w|,|a| sums per case; no CUDA.
Cheapest adoption: do not port numoracle; add S_i and B_i to the existing numeric-tier case runner and log headroom max|o-v|/B_i in the receipt; one MI210 calibration. Needs a read of the fork's test-backend-ops NMSE hook on the host.
Limits: no integer-dot quantized subject, no AMD result in the paper, single author, exploratory statistics.

## 3. addrmem - Writability and the Pathway (arXiv 2610.21553v1; Wei Gao, Cheng Tian, Duan Yang, Jianqing Yin) - FULL except appendices

| # | Claim | Verdict | Evidence |
|---|-------|---------|----------|
| 0 | Controlled GPT-2 bed with new modules, 50 synthetic facts, one init, three seeds, 2x2 (rows vs rows+projection, with/without anchoring) | CONFIRMED | Sec 4, Sec 8 limits |
| 1 | Row-only reaches 100% canonical but natural-question hits 5.3% (row) / 28.7% / 22.0% (row+proj, anchored), exact match 0 | CONFIRMED | Table 3 |
| 2 | Dev KL 1.663e-3 (row) vs 9.504e-3 (row+proj); anchored 8.16e-4 / 3.93e-3; PPL +0.087% / +0.344%; unwritten-entity canonical intrusion 68.7-81.3% | CONFIRMED | Tables 4, 5 |
| 3 | Qwen3.8-Flash-Next-FP8: 132/132 first-token top-1 (Adam, 60 it, independent write-measure-restore); matched 24: 13/13 Adam vs 2/13 SPSA; DeepSeek 1 promotion, 1 regression | CONFIRMED, narrowed | Table 6; first-token only; saved records, no fresh replay |
| 4 | No joint capacity, sequential retention, transfer, full-answer or production OAW measurement | CONFIRMED | Sec 7.2, 7.3, 8 |
| 5 | Net reading for table-only fact editing | PARTIAL | My synthesis; mechanism not isolated (RK changes parameter count and sharing together) |

### What it means for table-only editing claims (shapes)
- Recall: easy to get on the written form (GPT-2 100% EM; Qwen 132/132 first-token). Shape: small n (50 facts; 132 independent targets), first-token rank, restored after each target; five of 24 and one of 132 argmax tokens decode to whitespace.
- Transfer: row-only, canonical-trained writes give 5.3% lexical hits on a new question form (GPT-2, 3 seeds, 1 init); the shared readout is what moved it (28.7%) and what raised drift 5.7x. This weakens, but does not refute, a table-only rephrase claim; it is a different model, different training of the facts, and a lexical hit.
- Retention of general ability: GPT-2 only (WikiText slice 8,064 positions): PPL +0.087% to +0.344%. Qwen: none (four hand-picked controls at zero change, which informed the write set).
- Sequential-edit scaling: NOT-FOUND-IN-SOURCE (explicitly unmeasured).
- Specificity: same-relation unwritten entities emit another written target 68-81% on the canonical form (GPT-2); Mubit's off-topic collision count (0/64) does not probe this.
- Materials private; no rescoring possible.

### What the independent GGUF overlay check must measure (amends d12 Probe 2 / w3d item 3)
Full-answer decode (strict EM and boundary-aware hit separately); at least two unseen paraphrases per fact per arm (tail-only / table-only / both); n>=50 same-relation unwritten-entity controls scoring intrusion of any patched target; a k-sweep (1, 32, 128, 512 facts) with KLD/PPL on the existing 10,240-token run; table-only vs tail-only drift reported separately (the patch carries 8 of 9.73 MiB as dense tail deltas per d12).

### Hardware
Additive row-delta overlay on a host table: Zen 5 gather+add, works (as in d12); MI210 unaffected while PLE stays on host. Nothing here needs MFMA.

## Derived-actionables ledger
| ID | Action | Disposition |
|----|--------|-------------|
| W4A-01 | Amend W3A-01: bounded witness search (21 value policies x 3 seeds) for survivors; report "unresolved" not "equivalent"; input-buffer hash before/after | task |
| W4A-02 | Numeric tier: per-element derived bound B_i from S_i with headroom in receipt; apply to Q8_0 VNNI and MI210 fp16 MFMA GEMV; also supplies the vacuity check; NMSE/KLD kept as policy gates | task |
| W4A-03 | One-minute MI210 MFMA accumulator truncation + fp16 flush calibration | task |
| W4A-04 | Amend the overlay ability check with the five measurements above | task |

## Dive-surfaced sources
- https://arxiv.org/pdf/2610.25317 ("Atoms, Not Knowledge: What Production-Scale Addressed-Memory Writes Deposit"; seen in a search result, described as building on addrmem; unread): ingest-and-dive. It is the only one listed; reason: production-scale write evidence on the same table class as the Qwen4 overlay.

Adversarial pass: one or two searches each. numoracle: only the paper and a digest listing; no replication or criticism found. addrmem: no criticism found; a follow-up (2610.25317) exists. kernelmutate: not searched beyond the paper (negative results provisional; the final-wave search budget was spent on the other two).

Artifact audit: clean
