# Dive w3a: kernel-oracle mutation analysis and ForgeKernel (2026-12-06)

Lane context cited at `5d731fe`. Both papers read in full from arXiv HTML v1.

## gkmutation: Measuring the Checker (arXiv 2609.22220v1, Du, Luu, Huang, Ng; NUS/NTU/VinUniversity)

| # | Claim | Verdict | Evidence |
|---|-------|---------|----------|
| 0 | Official KernelBench allclose check misses 16.9% of witnessed faults; arithmetic 8.7%, boundary 22.9%, sync 27.8%, precision 78.6% | CONFIRMED | Table 1 (6,136 killed, 1,248 missed of 7,384), Table 2 |
| 1 | Tolerance vacuity plus a legitimate-variance ceiling; a reconstructed fuzzer falsely rejects correct kernels 107 times | CONFIRMED (fuzzer is the authors' reconstruction) | Sec 2-3, Fig 2, Sec 5 |
| 2 | KBV gain +8.5 = +4.0 hidden inputs + 4.5 tighter tolerance; constant rescaling cannot reach boundary/index faults | CONFIRMED | Sec 5 |
| 3 | Two-input set-cover suites: 98.0% (94.8% held-out) vs 83.1% official | PARTIAL, in-sample on own fault rules | Table 3 |
| 4 | Witnessed denominator, hash-based equivalence filter, taxonomy beats concrete mutants as generator knowledge | CONFIRMED | Sec 3, Table 4 |
| 5 | Limits: 124 rules on naive LLM-written CUDA, H100 only, no tensor-core or double-buffered faults | CONFIRMED | Sec 9 |

Title confirmed (the surfaced description was right). Anchors are in `out/gkmutation.json`.

### Principles and hardware assessment

| Principle | MI210 gfx90a | Zen 5 AVX-512 |
|---|---|---|
| Score a gate by planted-mutant kill rate by fault family | Works. hipRTC can compile mutants at runtime; port cost small for a hand-written 10-20 mutant set, moderate to automate the 124 rules. Not run here. | Works with change. Mutants are C intrinsics rebuilt with the normal build (tens of seconds each), so a small curated set only. |
| Admit a mutant to the denominator only with a validity-gated kill witness; hash compiled images to drop equivalents | Works (hash the extracted code object) | Works (hash the object file) |
| Tolerance vacuity: blind band grows with reduction size | Applies only to NUMERIC-tier checks (NMSE/KLD/ppl); does not apply to the bit-identity-with-anchor check (`autokernel-akx-program.md:L216`) | Same |
| Variance ceiling: use same-sign inputs when scaling magnitudes | Works, needed for MFMA fp16/i8 accumulation stress | Works |
| Hidden cases must vary shape/alignment, not only scale | Works, consistent with the non-aligned coverage spec in w2c | Works |
| Fault-family taxonomy beats listing concrete faults in the test-generator prompt | Works if a generator is used; the loop is retired (`autokernel-akx-program.md:L156`), so knowledge-only | Same |

### Answers to the questions

1. Weak-oracle facts: official check kills 83.1% of witnessed mutants; escape rates per family are in the claim table; survivors concentrate in precision, sync and boundary faults and in transposed-conv and reduction problems (40-73% lost), and deep homogeneous networks (VGG-19 90% survival).
2. Rules that transfer to our keep gate: (a) NUMERIC-tier checks need an all-zeros/constant-output vacuity test using the output RMS the guard-band receipts already carry (`autokernel-akx-program.md:L387-388`); (b) hidden or canary cases must vary shape and alignment (reinforces D6-D08-05); (c) any new canary must be proved by seeded mutants in the precision, sync and index families, not only boundary and race.
3. What these papers ADD to d08/w2c: a measured fault taxonomy and the kill-witness scoring rule. They do not address cheating (caching, delegation, hard-coding), which stays with the d08 items (hash-pinned acceptance file, byte-pinned artifact, address rotation, banned-call scan). They CONTRADICT nothing; they narrow one point: hidden distributions that only rescale inputs are worth little (+4.0 vs +4.5 for tolerance), so hidden cases should be structural.
4. Is a mutation step for our gate cheap and decision-changing? Yes, narrowly. The lane already ran seeded boundary and race faults (8/8 ops caught on MI210, `autokernel-akx-program.md:L52`); the probe is to extend that to 10 precision/sync/index mutants of one HIP op and one AVX-512 op. Because the main check is bit-identity, expect most to die; survivors identify input-excitation gaps. Decision changed: whether the gate needs more canary families before any kernel search is reopened.

## forgekernel: ForgeKernel (arXiv 2611.04998v1, Tsinghua and ModelBest, OpenBMB)

| # | Claim | Verdict | Evidence |
|---|-------|---------|----------|
| 0 | It is a vendor agent system (arch agent Claude Fable 5.1, coding agent Claude Opus 5), not independent CANN-Bench model results | OVERTURNED vs surfaced description | Sec 4.1 |
| 1 | 25 of 29 NVIDIA configs match or beat expert reference (+10% geomean); +1.6% over expert libraries only; +25.1% over public best on 8 CANN level-4 ops | CONFIRMED, headline narrowed | Abstract, Sec 4.2 |
| 2 | CANN season-1 A3: 1,060/1,060 standard, 4,185/4,240 hidden, still rank 1 | CONFIRMED | Sec 4.2 |
| 3 | Reward-hacking handling is limited to delegation rejection, hidden reference source, stronger judges; no hacking study | PARTIAL | Sec 3.4, 4.1, App A, Table 3 |
| 4 | Ablations are single-run and mixed in sign | CONFIRMED | Table 3 |

No per-model results exist. Reward-hacking observations: none reported as such; the one relevant data point is an ablation arm that passed output-error checks while lowering internal precision, which is the precision-fault blind class from gkmutation (the paper does not make that link). Appendix A judges add a cosine bound for small-output kernels "would pass a fixed absolute tolerance trivially", which is the tolerance-vacuity fix in practice.

### Principles and hardware assessment

| Principle | MI210 | Zen 5 |
|---|---|---|
| Architecture agent separated from coding agent, milestone plans | Works (hardware-neutral process); port cost: new prompts only | Works as process |
| Sealed source-hidden reference reused as next baseline | Works; fits our champion-anchor replay | Works |
| Mechanism validation in acceptance (declared profile change must appear) | Works with change: use code-object metadata (VGPR, LDS) and objdump; small | Works with change: instruction-mix check |
| Probe-validated knowledge base | Works with change: contents are Hopper/Blackwell-specific (SASS, TMA, warp roles) and unusable as-is; must be rebuilt from MI210 probes, moderate cost | Same, rebuild |
| Judges with cosine bound and adversarial inputs for small outputs | Works | Works |

Nothing here measures MI210 or Zen 5; the claim that the pattern helps there is untested. The lane retired autonomous MI210 search loops on 2026-12-03 (`autokernel-akx-program.md:L156`), so adoption is monitor only.

## Derived-actionables ledger

| ID | Action | Disposition |
|----|--------|-------------|
| W3A-01 | Mutation-kill table: 10-20 precision/sync/index/semantic mutants of one HIP op and one AVX-512 op through the full keep gate (extends the seeded boundary/race proof) | task |
| W3A-02 | NUMERIC-tier vacuity check (zeros/constant output must FAIL on longest-KV softmax/FA case) | task |
| W3A-03 | Mechanism-signature field in keep receipt (declared vs observed VGPR/LDS/instruction mix) | monitor |

## Dive-surfaced sources

- https://arxiv.org/pdf/2611.15441 (KernelMutate, mutation-guided validation of generated GPU kernels; title only seen): ingest-and-dive.
- https://arxiv.org/pdf/2610.38983 (Beyond atol and rtol: Sound Test Oracles for Low-Precision GPU Kernels; title only seen): ingest-and-dive.

Adversarial pass: one search each. gkmutation: artifact on Hugging Face (Elfsong/KernelBench-M); no critique found. forgekernel: press restatements (Beijing Daily and donews) of the leaderboard rankings, one score differing slightly (0.814101 vs 0.815204); no independent replication found. Negative results provisional.

Artifact audit: clean
