> **INTERNAL STAGING ONLY — EXTERNAL SUBMISSION HELD PENDING OPERATOR TEXT SIGN-OFF.**
> **AI-assisted disclosure (mandatory, retain in every external version):** drafting and benchmark automation were AI-assisted (Claude, Codex); a human operator governs, verifies and holds final authorship review.

# AMD-UP-5: publication, developer-program brief and MI350P evaluation request

> STATUS: INTERNAL DRAFT — DO NOT SUBMIT WITHOUT OPERATOR FINAL TEXT SIGN-OFF
>
> **AI-Assisted Disclosure (operator Round-2 A1, MANDATORY):** drafting and benchmark automation were AI-assisted (Claude, Codex); a human operator governs, verifies and holds final authorship review. Retain this disclosure in every external version.
>
> **LOCAL DRAFT ONLY — OPERATOR APPROVAL REQUIRED BEFORE ANY EXTERNAL PUBLICATION, SUBMISSION, OR AMD COMMUNICATION.**
> Nothing here has been sent, posted or published. No benchmark was run to write it.

Prepared 2026-12-08 for INF-88. Sources: [`article-claim-ledger.md`](article-claim-ledger.md) (IDs A1-A12, B, C, D, E), [`contribution-ledger.md`](contribution-ledger.md) (G1-G3, A1), [`hybrid-speculation-plan.md`](hybrid-speculation-plan.md), [`gpu-candidates.md`](gpu-candidates.md), [`cpu-candidates.md`](cpu-candidates.md), INF-88 sections 0, 6, 8, 9. Note that `A1` in the article ledger (KV layout) and `A1` in the contribution ledger (AITER issue) are different items; the latter is written "AITER-A1" here.

**Order of external steps (operator, 2026-12-04):** 1 llama.cpp PR (merged or under public review) → 2 AITER issue → 3 developer-program brief → 4 hardware ask → 5 article.

**Readiness today:** none of the three drafts can be sent. Steps 1 and 2 have no public link, and **no production-era performance claim is publication-ready**. The only v11 production (`32a68f07a`) GPU pair in the article ledger (A2) has no recorded reps, model path or flags.

**2026-12-25 v14@3be46ad2a evidence refresh (internal; replaces stale "v11" / "pending v13.1 n>=5" references):** EIR@44ca23fab (epyc-inference-research) supplies n=5/arm thermally gated (HBM <= 62 C, ~299 W) v14 data: C-2 KV head-major 128K 10.04 -> 13.09 t/s (+30.4%, CI excludes 0; 32K/64K not significant), C-6 Q8_0/Q4_0 vs Q8_0/Q8_0 128K -10.6% (not significant), VRAM 38.44 -> 37.42 GiB, C-4 FA shapes 64K 215/425/447 us and 128K 442/738/777 us (nq=1/4/5). G1 `set-rows.cu`: `test-backend-ops -o SET_ROWS` 179/179 PASS (base and patched), ABBA x4 bit-exact, -0.8% to -13.7% for <= 6144 blocks, neutral above (fallback). Disclose: built and tested only on a ROCm 6.2.0-66 compat base (`dd099a6bf`); upstream HEAD needs ROCm >= 6.3 and was not built; gfx942 and gfx950 untested, no numbers. `g1_pr_draft.md` is in the receipt. `v13.1@b50185a54` stays live production until operator v14 cutover sign-off. All `[PENDING LINK]` and operator-contact placeholders below remain unfilled; no hours, prices or endorsements are asserted. Nothing has been sent.

---

## 1. Technical article

### 1.1 Working title and abstract

**Title:** Optimizing Low-Batch LLM Decoding on an AMD Instinct MI210 (CDNA2)

**Abstract (draft):** Low-batch decoding of quantized models is limited by how much memory each token reads and how well kernels stream it. On one Instinct MI210 we measured the sustainable HBM bandwidth, then studied KV-cache layout and long-context attention in an experimental llama.cpp fork. We report where a per-head contiguous KV layout helped, where it did not, and how close one attention kernel came to the measured ceiling. These are observations from experimental builds, not production or upstream results.

The one claim to lead with: **KV memory layout can matter at very long context, and the effect depends on depth** (article A1).

### 1.2 Outline bound to the claim ledger

Era labels: **PROBE** = hardware measurement, no model kernel; **EXPERIMENTAL** = fork lineage build `48b191b4c`, not the production binary. Every row is an observation with no protocol id.

| § | Section | Ledger ID | Receipt-backed content | Era | Caveat that must appear beside it | Before publication |
|---|---|---|---|---|---|---|
| 1 | Why low-batch decode is bandwidth-bound | none | Qualitative only | n/a | No numbers | Editorial review |
| 2 | System and method | A header, B | EPYC 9655, one MI210 (gfx90a), ROCm 6.2 | n/a | No unmodified-upstream MI210 baseline exists | Record model path, flags, clocks |
| 3 | Measured ceiling | A3, C2 | Copy best 1433.34 GB/s, median 1412.52; triad best 1371.06; datasheet 1638.0. 2^26 doubles per array, 10 warmup + 50 timed. `data/mi210-achievable-bandwidth/20260803T124401Z/receipt.json` | PROBE | Receipt grade is OBSERVATION. Name the denominator for every percentage | Protocol re-run |
| 4 | KV layout at long context | A1, D1 | Qwen3.8-27B Q8_0, decode 32 tokens at depth 131072: 18.95 / 18.71 t/s (default) vs 30.09 / 30.82 t/s (`LLAMA_KV_HEAD_MAJOR=1`); means 18.83 → 30.455 (+61.7%). ABBA n=2 per arm, no speculation, I8PC=0. `WAVES34-35AB-C27R20-MI210.json` | EXPERIMENTAL | Opt-in, default off. **At depth 32768 the new layout was slower** (35.33 / 35.06 vs 37.65 / 35.48). The 64k default arm was unstable (30.69 vs 23.12). Model path, ngl, ub, fa not recorded | n≥5 re-run with full shape |
| 5 | Attention kernel against the ceiling | A4, C3 | 27B head geometry, d=128k, Q8_0 K/V: nq=1 1215.3 GB/s physical (234.7 us), nq=4 998.9, nq=8 878.4. nq=1 is 84.8% of measured 1433.34 (74.2% of datasheet). Same receipt file | EXPERIMENTAL | Op-level, reps not recorded. Not an end-to-end gain: the related Waves 32B+33 end-to-end ABBA moved +0.62% at d64k | Reps, raw timings |
| 6 | Quality of an asymmetric KV option | A6 (quality only) | K=Q8_0, V=Q4_0, 16-chunk WikiText-2: 27B PPL 7.4592 → 7.4719, mean KLD 0.001482, same top-p 98.064%; 35B PPL 7.3302 → 7.3641, KLD 0.006736, same top-p 96.716% | EXPERIMENTAL | Opt-in; not bit-exact; no end-to-end t/s receipt | Optional section; cut if no speed result |
| 7 | Limits and negative results | A1, A4, E | Shorter-depth loss; small end-to-end effect of op gains | EXPERIMENTAL | As above | none |
| 8 | Reproduction, links, credits | D | Commands, SHAs, receipts, AI-assistance disclosure | n/a | Credit upstream ports; no AMD endorsement implied | Public repo, licence check, scripts |

The minimal-code listing for §4 must come from a public branch: [PENDING LINK: public branch with the measured code].

The upstream PR kernel (`SET_ROWS`, section 2) is not in this article. It can be added as a sidebar once it has a full receipt and an upstream build.

### 1.3 Excluded or not-ready claims

| Excluded | Reason (ledger) |
|---|---|
| Any "faster than upstream llama.cpp" statement | No upstream measurement (B, E1) |
| A2 v10 → v11 pp512 / tg64 | Reps, model path, flags unrecorded; v11 tg64 is below earlier lineage steps, unexplained |
| A1 at 32k or 64k; the I8PC add-on figure | Slower or unstable cells; add-on is not part of the ABBA |
| A5 Wave 10-21 package gains | Fork-to-fork, n=2 per arm; one MTP arm not bit-exact |
| A6 KV VRAM saving figure; any Q8-equivalent GB/s | VRAM is published/handoff only; equivalent bytes are not physical bandwidth |
| A7, A8 served np × context matrices | Published-only or earlier-champion; A7 raw receipt not found |
| 92.28 → 132.30 t/s as a flag effect | Different prompts and harnesses (E2) |
| A9 launch-count reduction | Underlying trace not opened |
| A10 long-context prefill ratios | Rows folded despite missed or failed clauses |
| A11, A12 | Different model versions; recipe changed |
| "TB/s equivalent" speculative figures; 1,330 / 1,293 GB/s; "1,500-1,600 practical" | Not bandwidth, or no raw receipt (C, E3-E5) |
| `SET_ROWS` speedup without its regression | Slower at large block counts (section 2) |
| DS41 12-08 repeat (`4bd8c2287`), including its 1.73x | `INCONCLUSIVE`; no-speculation arm about half of 12-04, unexplained |
| Expert-cache "5.71x" | Against the fastest static arm in the same receipt it is 1.38x, and that arm differs in mmap and split; another run has the opposite sign |
| Scratch-only hybrid rows (P2, P3) | No durable receipt |

### 1.4 ROCm Blogs frontmatter template (MyST Markdown)

**Not verified against the current `ROCm/rocm-blogs` metadata guide.** The field set follows the task requirements; confirm names and allowed values before submission.

```yaml
---
blogpost: true
blog_title: "Optimizing Low-Batch LLM Decoding on an AMD Instinct MI210 (CDNA2)"
date: TBD
author: TBD            # operator decides the public byline
categories: TBD        # pick from the repo's allowed list
tags: [LLM, Inference, Quantization, HIP, Memory]
target_hardware: "AMD Instinct GPUs"
rocm_stack: "ROCm, HIP"   # state the exact measured version in the body: ROCm 6.2
myst:
  html_meta:
    "description lang=en": "TBD"
    "keywords": "AMD Instinct, MI210, ROCm, HIP, LLM decoding, KV cache"
---
```

### 1.5 Publishing checklist: `epyc-web` first, then ROCm Blogs

- [ ] Steps 1-4 done, or the operator changes the order.
- [ ] Every number re-checked against its raw receipt; key plot reproduced from raw data; units and uncertainty shown.
- [ ] §4 and §5 re-measured under a named protocol, or each labelled "observation".
- [ ] Independent technical and editorial review; licences, authorship, AI-assistance disclosure.
- [ ] Public name is **PestoPoppa Inference Lab**. Fix the root `README.md:35` naming violation (contribution ledger §4) before linking the repo.
- [ ] No private URLs, local paths, credentials or model weights.
- [ ] Operator approval; publish in the `epyc-web` blog section.
- [ ] Re-verify the ROCm Blogs route. As checked 2026-12-04: `ROCm/rocm-blogs` was live, carried an August migration notice, and takes a `blog-create` issue and then a PR.
- [ ] Ask for an **AMD-side sponsor**. The PR template's CI-enforced legal review requires clearance for performance claims, by a route written for AMD employees. Without clearance, remove relative claims (including +61.7%).
- [ ] Ask about exclusivity, prior publication on our site, and licensing (no licence file in the repo as checked).
- [ ] Operator approval; open the issue, then the PR. Acceptance is not guaranteed.

Later topics, after their own evidence gates: CPU memory-roofline article, hardware-aware speculation, hybrid EPYC-Instinct execution, expert-aware scheduling.

---

## 2. Developer-program technical brief (step 3)

**DO NOT SEND while any `[PENDING …]` marker remains.** Route: AMD AI Developer Program, `ai_dev_program@amd.com`. Compute credits are a separate request through AMD Developer Cloud (`devcloudrequests@amd.com`). Re-check both addresses before use.

> **Subject:** Open-source LLM inference work on EPYC + Instinct MI210
>
> Hello,
>
> PestoPoppa Inference Lab works on local LLM inference on an AMD EPYC 9655 with one Instinct MI210, using llama.cpp. We would like to contribute upstream and to check whether our work carries to newer Instinct GPUs.
>
> **1. llama.cpp contribution:** [PENDING LINK: Step 1 llama.cpp PR]
> A CDNA2 `SET_ROWS` kernel for Q8_0 destinations. In op-level tests on our fork build (ROCm 6.2.4, not an upstream build), output bytes matched in 16 of 16 runs of a 30-shape ABBA, and all 24 shapes with up to 64 rows were 4.3% to 17.3% faster. **Without a size gate, some 512-row shapes were slower, by up to 50.4%.** [PENDING: gated-patch receipt and ROCm ≥ 6.3 upstream build result]
>
> **2. AITER question:** [PENDING LINK: Step 2 AITER issue]
> [PENDING: one-sentence summary of the issue as filed]
>
> **What we do not have:** a measurement of unmodified upstream llama.cpp on our MI210, or any result on CDNA3 or CDNA4.
>
> **What we are asking for:**
> - a ROCm / AITER performance engineering contact;
> - guidance on cross-architecture CI for contributions we cannot test ourselves;
> - an editorial contact or sponsor for a possible ROCm Blogs article;
> - information on routes to MI300X / MI350-series time (cloud or CI), and whether any MI350P evaluation, loan or remote EPYC + MI350P option exists. We understand these may not be program benefits.
>
> Links: [PENDING: operator-supplied repository and profile links]
>
> [PENDING: operator name and signature]

Internal notes, not to be sent:
- The 30-shape receipt is `amd_up4_rocm624_abba_receipt.json` (`EIR@4c4245c55`), n=8 per arm, no protocol id. It measured the **ungated** kernel and has had no independent review.
- The gated diff (≤ 6144 blocks) has not been compiled or run as written. The 78-shape crossover table lacks binary SHA, reps and hashes, so it is not quoted.
- Clean upstream HIP builds need ROCm ≥ 6.3; this host has 6.2.4. Do not upgrade the production host.
- AITER-A1 has no draft and no chosen operator. The only timings show AITER ahead of our kernels and are scratch-only, so the issue should not be framed as an improvement we offer.
- C1 (AVX-512 `quantize_row_q8_K`) is omitted: attribution review open and no stored receipt.

---

## 3. MI350P evaluation request (step 4)

**DO NOT SEND before steps 1-3.** Access to MI350P is unconfirmed.

### 3.1 Request text (draft)

> We request a bounded evaluation on one MI350P: a physical loan, a qualified development system, or a remote dedicated EPYC + MI350P host. If none is available, MI300X or MI350X time would still let us test kernel portability, though not MI350P board behaviour or its PCIe topology.
>
> Questions: (1) Do our kernels build and give identical results on newer CDNA? (2) Where do the size gates tuned on MI210 move? (3) How does 144 GB of HBM change the choice between GPU-resident and CPU-GPU execution?
>
> Outputs: test results including failures and slowdowns, upstream PR updates, and a technical write-up. We make no promise of speedups or dates.

Why MI350P: AMD lists 144 GB HBM3E, 4 TB/s peak bandwidth, PCIe 5.0 x16, passive double-slot, 600 W maximum / 450 W configurable (manufacturer specs as recorded 2026-12-04, not measurements).

### 3.2 GPU-hour derivation

`device-hours = Σ (arch × candidate × cells × arms × reps × wall seconds per cell-arm-rep) / 3600 + build + profiling + retest`

Arms = baseline and patched. Reps = 5 (minimum for a claim of about 5%; claims of 2% or less need 10; maximum 8 for the hybrid rows, per the hybrid plan). Cell counts below are proposals.

| Phase | Arch | Item | Cells | Arms | Reps | Cell-runs | Wall per cell-run | Hours |
|---|---|---|---|---|---|---|---|---|
| Pilot | 1 (MI350P, or the substitute offered) | G1 `SET_ROWS` Q8_0 crossover | 78 shapes | 2 | 5 | 780 | TBD-from-pilot | TBD-from-pilot |
| Pilot | same | G2 multi-workgroup `ARGMAX` | 4 (large vocab, 8 rows, non-multiple-of-4, ties) | 2 | 5 | 40 | TBD-from-pilot | TBD-from-pilot |
| Pilot | same | G3 M=1 GEMV | 12 (3 types × k=2048/5120 × aligned/unaligned) | 2 | 5 | 120 | TBD-from-pilot | TBD-from-pilot |
| Expansion E4 | CDNA4 vs the local MI210 | Equal working set, then best feasible config | TBD (models × configs) | 2 | 5 | TBD | TBD-from-pilot | TBD-from-pilot |
| Expansion E5 | MI350P + EPYC host only | CPU-only / resident / hybrid × np 1 and 4 | 6 per model | paired | 5 | 30 per model | TBD-from-pilot | TBD-from-pilot |
| Overhead | per arch | Build and parity tests | n/a | n/a | n/a | n/a | TBD-from-pilot | TBD-from-pilot |
| Overhead | per arch | Profiling | n/a | n/a | n/a | n/a | TBD-from-pilot | TBD-from-pilot |
| Overhead | per arch | Retest of failed or noisy cells | n/a | n/a | n/a | n/a | TBD-from-pilot | TBD-from-pilot |

No price is quoted. MI210 baseline runs use our own card and are not part of the request.

**Initial pilot cap: 8 device-hours**, including build and profiling. This reuses the E4 pilot planning cap; it is not derived from timed runs. Run order: build and parity, G1, then G2 and G3. Time the first cells, fill the TBD column, and stop at the cap.

**Expansion gate (all required):**
1. Builds and passes correctness on the target; confirm the device target ID from the runtime.
2. At least one candidate shows a gain over the unpatched kernel on the same build, with the interval excluding 1.0.
3. The TBD durations are filled, and the expanded budget is recomputed from them.
4. Operator and provider both approve. Planning caps for E5 (8 device-hours) are not estimates.

If parity fails, report the failure class and stop. G2 and G3 are unselected `needs-evidence` candidates (G2 needs a rebase onto upstream #33974). G1 and G3 are CDNA2-guarded, so testing them on newer targets needs a deliberately widened guard.

### 3.3 Hypotheses the access would test (all unmeasured)

- HY-6: 144 GB may let Q38FN (87.24 GiB of weights) run GPU-resident; KV, drafter and scratch must also fit.
- HY-7: PCIe 5.0 may narrow, but not remove, the transfer penalty.
- HY-8: gfx90a-tuned behaviour may not carry to gfx942 or gfx950.

E5 is conditional on the local E0 → E1 → E4 path. MI350X results will not be presented as MI350P results.

### 3.4 Constraints to settle before accepting hardware (operator)

PCIe lanes and NUMA root, BAR/IOMMU, power headroom and connectors, directed airflow for a passive card, chassis qualification, driver and ROCm support. Do not assume the MI210 cabinet is safe at 450-600 W. No loan terms, shipping details or host changes without operator approval.

## v14@3be46ad2a Internal Refresh Addendum (2026-12-26)

- **Stack anchor (AMD-UP-5 internal staging):** v14@3be46ad2a, 9/9 production ports verified; MI210 (gfx90a) + EPYC Zen 5 hybrid serving.
- **Reminder:** re-check the ROCm Blogs submission destination and its current requirements before any submission.
- **AI-assisted disclosure (draft, operator sign-off required):** Analysis, drafting and measurements for this item were AI-assisted (Claude, Anthropic) under operator direction on v14@3be46ad2a. The human author reviewed, reproduced and takes responsibility for every claim before any external use. No text here is final.
- **EXTERNAL_PUBLICATION_AUTHORIZED: false** — pending final operator text sign-off.

## 2026-12-28 internal staging refresh (AMD-UP-5)
- **Route check (read-only, 2026-12-28 13:33 UTC):** https://raw.githubusercontent.com/ROCm/rocm-blogs/release/README.md returned HTTP 200. It carries a scheduled-migration notice (archive window 2026-08-07, already past) pointing to an AMD Confluence page for submission process and metadata. The destination and the frontmatter field set are therefore **still unverified**; recheck before any submission. No AMD contact or posting was made.
- **Receipts (all verified to exist in git on 2026-12-28):** stack v14@3be46ad2a (epyc-llama); EIR@44ca23fab (n=5/arm C-2/C-4/C-6, G1 179/179); EIR@8a760c730 (Wave 39 P-UPSTREAM-CPU-1, CPU, 3-rep ABC/CBA/ABC vs upstream 0a59041a3); EIR@651d3eb9d (Wave 40 P-UPSTREAM-GPU-1, 22/22 cells, ROCm 6.4.1 upstream arm vs ROCm 6.2.0 arms); EIR@4c4245c55 (AMD-UP-4 Q8_0 SET_ROWS, n=8/arm, no protocol id).
- **Scope:** Wave 39/40 are observations on this host and fork, not AMD-validated claims. EIR@90c836be1 (DM-LoRA v5 vs v4, :8198) is orchestrator routing context only and is excluded from every article and MI350P claim.
- **Held:** AMD legal clearance (X-2), human independent review and operator text sign-off remain open. Nothing here is submitted.
