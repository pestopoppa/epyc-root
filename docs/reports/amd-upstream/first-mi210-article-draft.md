> **INTERNAL STAGING ONLY — EXTERNAL SUBMISSION HELD PENDING OPERATOR TEXT SIGN-OFF.**
> **AI-assisted disclosure (mandatory, retain in every external version):** drafting and benchmark automation were AI-assisted (Claude, Codex); a human operator governs, verifies and holds final authorship review.

STATUS: INTERNAL DRAFT REFRESHED AGAINST v14@3be46ad2a (2026-12-25) — DO NOT PUBLISH WITHOUT OPERATOR FINAL TEXT SIGN-OFF

# Article draft: Long-Context Decode on an AMD Instinct MI210: When a Per-Head KV Layout Helps, and When It Does Not

> LOCAL DRAFT. Not submitted. Operator approval, an independent review and AMD legal clearance (`EXTERNAL-OPEN`) are required first. Every number maps to `article-claim-ledger.md` Part 0 (IDs in brackets). All results are observations: no protocol ID, ABBA n=2 per arm, experimental fork build `48b191b4c`, not production, not upstream.

**Topic choice.** Of the ledger's candidates, the KV layout study (C-2, C-3, C-4) is the strongest: it has a raw receipt, a measured ceiling (C-1), a negative result at shorter depth, and a numerical-equivalence check. Throughput-matrix and v10-to-v11 claims are excluded (C-7, ledger E).

## Abstract
Low-batch decoding of a quantized 27B model on one MI210 spends most of its time streaming the KV cache once context grows. We measured the card's sustainable HBM bandwidth (1433 GB/s), then tested an opt-in per-head contiguous KV layout. At 131,072 tokens of context, decode rose from 18.83 to 30.455 t/s (+61.7%, two runs per arm) with identical logits on a 16-chunk check. At 32,768 tokens the same layout was not faster. The attention kernel behind it reached 1215 GB/s physical at nq=1, 84.8% of the measured ceiling. These are observations from an experimental fork; we have no unmodified-upstream baseline.

## 1. Problem
Decode reads all weights plus the KV cache per token. At 128k context the KV read is large and its layout decides whether wavefronts read contiguous memory. The default layout interleaves heads, so a split-K attention kernel gathers strided data.

## 2. System and configuration
EPYC 9655 host; one Instinct MI210 (gfx90a:sramecc+:xnack-), ROCm 6.2; llama.cpp fork, GPU lineage `C27-r20-GPU` `48b191b4c` (b10902); Qwen3.8-27B Q8_0 (29,047,086,048 B), bench-style cell `p0_n32_d131072`, no speculative decoding. Not recorded in the receipt: `-ngl`, `-ub`, flash-attn flags, clocks. v13.1 (`b50185a54`) is a later lineage and is **not** the source of any number here.

## 3. Baseline
Baseline = the same build with `LLAMA_KV_HEAD_MAJOR=0` (default). Ceiling = STREAM-style copy probe, 2^26 doubles/array, 10 warmup + 50 timed: best 1433.34, median 1412.52 GB/s, 87.5% of the 1638 GB/s datasheet [C-1]. Every percentage below names its denominator.

## 4. Mechanism
`LLAMA_KV_HEAD_MAJOR=1` stores K and V as `[D, kv_size, H_kv]`, so each head's history is contiguous. With one workgroup per CU for n_kv >= 16384 and wave-independent split-K streaming, the kernel issues long sequential reads. Op-level result at d=128k, Q8_0 K/V [C-4]: nq=1 234.7 us, 1215.3 GB/s physical (74.2% of datasheet; 84.8% of measured copy); nq=4 998.9; nq=8 878.4 GB/s. The same kernel read 224.4 GB/s in an earlier verify-step census (ledger A4).

## 5. Correctness
16-chunk WikiText-2 check: mean KLD 0.000000, same-top-p 100.000% [C-3]. Source is the kernel-authoring handoff narrative, not a stored JSON; the article must say so or re-run it.

## 6. Results
| Depth | Default t/s (A1, A2) | Head-major t/s (B1, B2) | Verdict |
|---|---|---|---|
| 32,768 | 37.65, 35.48 | 35.33, 35.06 | no gain (slightly slower) |
| 65,536 | 30.69, 23.12 | not claimed | default arm unstable |
| 131,072 | 18.95, 18.71 (mean 18.83) | 30.09, 30.82 (mean 30.455) | +61.7% |
Units: tokens/s for tg32. With n=2 per arm no confidence interval is defensible; we report the raw arms. The ranges do not overlap at 128k (max 18.95 < min 30.09). Related waves moved end-to-end decode only +0.62% at d64k, so op-level bandwidth gains do not transfer one-to-one [ledger A4].

## 6b. v14@3be46ad2a re-measurement (EIR@44ca23fab, internal, n=5/arm)
Source: Wrap-Up #416 campaign receipt `AMD-UPSTREAM-MI210-CAMPAIGN-20261225` (epyc-inference-research@44ca23fab). Binary `v14_super_hip` at `3be46ad2a`, ROCm 6.2.0-66, MI210 gfx90a, `-fa 1 -ctk q8_0 -ctv q8_0 -ngl 99 -p 512 -n 32 -r 1`, interleaved ABBAABBAAB, one process per rep, thermal pre-gate HBM <= 62 C, peak run power ~299 W. CIs are Welch 95%.
**Claim C-2** (Qwen3.8-27B Q8_0, `LLAMA_KV_HEAD_MAJOR=0->1`, tg32 t/s):
| Depth | Default mean | Head-major mean | Delta | Verdict |
|---|---|---|---|---|
| 32K | 27.55 | 28.98 | +5.2% | not significant |
| 64K | 11.41 | 14.92 | +30.8% | not significant (CI spans 0) |
| 128K | 10.04 | 13.09 | +30.4% | significant (CI excludes 0) |
**Claim C-6** (`-ctv q4_0` vs `q8_0`, 128K): 13.35 -> 11.93 t/s, -10.6%, not significant; peak VRAM 38.44 -> 37.42 GiB (38441.7 -> 37415.6 MiB).
**Claim C-4** (closest v14 FA shapes, nq=1/4/5, mean us): 64K 215/425/447; 128K 442/738/777.
Figures (raw data): `fig1_mi210_kv_head_major_v14_n5.png`, `fig2_mi210_q8q8_vs_q8q4_and_bw_ceiling.png` in the receipt directory.
Honest context: the earlier `C27-r20` / `48b191b4c` n=2 numbers above (+61.7% at 128K) are historical; v14 at n=5 shows a smaller +30.4% at 128K, and absolute throughput is much lower than the historical run under thermal gating. Prefer the v14 figures. `v13.1@b50185a54` remains live production until operator v14 cutover sign-off. Still fork-only, no upstream baseline, ROCm 6.2 (upstream HIP needs >= 6.3).

## 7. Caveats
Opt-in, default off. Shorter depths do not benefit. n=2/arm, protocol-free, one host, one model. No upstream baseline (C-8, R2). Fork-to-fork only. ROCm 6.2; upstream HIP builds need 6.3+. Ledger Part E exclusions apply (no "x-times faster than upstream", no Q8-equivalent bandwidth). The n>=5 re-run (R1) is now done on v14@3be46ad2a (section 6b); operator text sign-off is still required.

## 8. Canonical submission routes (verified 2026-12-04, re-check before use)
1. **llama.cpp upstream PR** for any code (size-gated kernels): needs a clean upstream build; separate from the article.
2. **`epyc-web` blog** (our site) first; operator approves; name "PestoPoppa Inference Lab".
3. **ROCm Blogs** (`ROCm/rocm-blogs`): `blog-create` issue, then PR with MyST frontmatter (field set unverified vs current metadata guide). CI legal review requires AMD-side clearance for performance claims; seek a sponsor via the AMD AI Developer Program (`ai_dev_program@amd.com`, re-check address). Acceptance not guaranteed. `EXTERNAL-OPEN`.
4. **AITER issue / GitHub discussion** for kernel questions (separate artifact).

## 9. Ranked backlog of follow-on article proposals
1. **MI210 bandwidth ceiling and honest roofline accounting**: probe vs published figures, why "Q8-equivalent" and "apparent TB/s" are not bandwidth (ledger C, E3-E5). Evidence exists; needs a protocol re-run.
2. **CDNA2 `SET_ROWS` size-gate study**: byte-identical, 4.3-17.3% faster up to 64 rows, up to 50.4% slower at 512 without a gate. Needs gated receipt and ROCm 6.3 build.
3. **Speculative-verify attention (GQA-packed MFMA) on gfx90a**: spill removal 189 to 0, nq=4/8 GB/s. Needs end-to-end protocol runs.
4. **Cross-generation portability: MI210 vs MI300X/MI350P**: depends on the hardware request in `mi350p-one-page-proposal.md`; cannot start until access exists.

## AI-Assisted Content Disclosure (operator Round-2 A1 policy: MANDATORY)
This draft was produced with AI assistance: drafting, benchmark automation (campaign runner, ABBA harness) and arithmetic cross-checks were done by AI agents (Claude, Codex). A human operator governs the work, verifies the receipts, and holds final authorship and text review. Nothing here is published; the AI-assisted disclosure must be retained in any external version.

## 2026-12-28 internal staging refresh (AMD-UP-5)
- **Route check (read-only, 2026-12-28 13:33 UTC):** https://raw.githubusercontent.com/ROCm/rocm-blogs/release/README.md returned HTTP 200. It carries a scheduled-migration notice (archive window 2026-08-07, already past) pointing to an AMD Confluence page for submission process and metadata. The destination and the frontmatter field set are therefore **still unverified**; recheck before any submission. No AMD contact or posting was made.
- **Receipts (all verified to exist in git on 2026-12-28):** stack v14@3be46ad2a (epyc-llama); EIR@44ca23fab (n=5/arm C-2/C-4/C-6, G1 179/179); EIR@8a760c730 (Wave 39 P-UPSTREAM-CPU-1, CPU, 3-rep ABC/CBA/ABC vs upstream 0a59041a3); EIR@651d3eb9d (Wave 40 P-UPSTREAM-GPU-1, 22/22 cells, ROCm 6.4.1 upstream arm vs ROCm 6.2.0 arms); EIR@4c4245c55 (AMD-UP-4 Q8_0 SET_ROWS, n=8/arm, no protocol id).
- **Scope:** Wave 39/40 are observations on this host and fork, not AMD-validated claims. EIR@90c836be1 (DM-LoRA v5 vs v4, :8198) is orchestrator routing context only and is excluded from every article and MI350P claim.
- **Held:** AMD legal clearance (X-2), human independent review and operator text sign-off remain open. Nothing here is submitted.
