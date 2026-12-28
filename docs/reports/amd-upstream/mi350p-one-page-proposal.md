> **INTERNAL STAGING ONLY — EXTERNAL SUBMISSION HELD PENDING OPERATOR TEXT SIGN-OFF.**
> **AI-assisted disclosure (mandatory, retain in every external version):** drafting and benchmark automation were AI-assisted (Claude, Codex); a human operator governs, verifies and holds final authorship review.

# MI350P Evaluation: One-Page Hardware Proposal

Status: LOCAL DRAFT. Nothing sent. Operator approval needed before any AMD contact (see `publication-and-mi350p-brief.md` §3, order step 4). Prepared 2026-12-21.

## 1. Who and what
PestoPoppa Inference Lab runs local LLM inference on one AMD EPYC 9655 host with one Instinct MI210 (gfx90a, ROCm 6.2). We keep two lineages of an experimental llama.cpp fork: a CPU lineage (AVX-512, memory-roofline work) and a GPU lineage (HIP, gfx90a). Both went from production v11 (`32a68f07a`, b10944) to v13.1 (`production-consolidated-v13.1@b50185a54`, `llama.cpp-experimental`). The GPU lineage forked at `C27-r20-GPU` `48b191b4c` (b10902).

## 2. Reproducible results so far (all observations, none upstream-baselined)
| Result | Value | Receipt (see `article-claim-ledger.md`) |
|---|---|---|
| MI210 sustained HBM copy | 1433.34 GB/s best, 1412.52 median (87.5% of 1638 datasheet) | ledger A3 |
| 27B Q8_0 decode at 128k depth, per-head KV layout (opt-in) | 18.83 to 30.455 t/s, ABBA n=2/arm; slower at 32k | ledger A1 |
| Long-context attention op, nq=1 | 1215.3 GB/s physical (84.8% of measured) | ledger A4 |
| Q8_0 `SET_ROWS` CDNA2 kernel | 16/16 byte-identical; up to 64 rows 4.3-17.3% faster; ungated, some 512-row shapes up to 50.4% slower | brief §2, `amd_up4_rocm624_abba_receipt.json` |

We have no measurement of unmodified upstream llama.cpp on MI210 and none on CDNA3 or CDNA4. That gap is the reason for this request.

## 3. Open-source objectives
1. Upstream llama.cpp PR for the size-gated `SET_ROWS` Q8_0 kernel (CDNA2-guarded; clean upstream HIP builds need ROCm 6.3 or later).
2. AITER question and issue (AITER timings currently ahead of our kernels; framed as a question, not an offer).
3. Public technical article and a reproducibility bundle (scripts, SHAs, raw receipts).
4. Candidates G2 (multi-workgroup `ARGMAX`) and G3 (M=1 GEMV) only if they pass evidence gates; both are `needs-evidence`.

## 4. Cross-generation matrix (what we want filled in)
| Arch | Device | Role | Status |
|---|---|---|---|
| gfx90a (CDNA2) | MI210, local | reference, all baselines | measured |
| gfx942 (CDNA3) | MI300X, cloud time acceptable | portability, size-gate movement | not measured |
| gfx950 (CDNA4) | MI350P preferred (or MI350X) | primary target; 144 GB HBM3E, 4 TB/s, PCIe 5.0 | not measured |
Per cell: builds, byte/parity-correct, baseline vs patched time with intervals. MI350X results will not be labelled MI350P results.

## 5. Bottom-up GPU-hour derivation
`hours = architectures x candidates x shapes x arms x reps x seconds-per-run / 3600 + overhead`. Arms = 2 (baseline, patched). Reps = 5. Seconds-per-run is an explicit assumption of **30 s** per cell-run (bench cell incl. warmup). It is not measured on gfx942 or gfx950; the pilot replaces it.
| Item | Arch | Shapes | Arms | Reps | Runs | Hours at 30 s |
|---|---|---|---|---|---|---|
| G1 `SET_ROWS` crossover | 2 (gfx942, gfx950) | 78 | 2 | 5 | 1560 | 13.0 |
| G2 `ARGMAX` | 2 | 4 | 2 | 5 | 80 | 0.67 |
| G3 M=1 GEMV | 2 | 12 | 2 | 5 | 240 | 2.0 |
| Subtotal | | | | | 1880 | 15.7 |
| Build and parity (2 arches x 1 h) | | | | | | 2.0 |
| Profiling and retest of noisy cells (30% of subtotal) | | | | | | 4.7 |
| **Total, both arches** | | | | | | **about 22.4** |
Per-arch share is about 11.2 h. **Pilot ask: 8 device-hours on one MI350P** (build, parity, G1 on 39 shapes, G2, G3), stop at the cap. Expansion needs: builds and passes parity; at least one candidate with a gain whose interval excludes 1.0; the 30 s assumption replaced by timed values; operator and provider approval. No price quoted. Hosting an EPYC + MI350P pair (for CPU-GPU hybrid hypotheses HY-6 to HY-8) is a separate, later request.

## 6. Constraints and non-promises
No speedup or date is promised. We report failures and slowdowns. Platform needs (PCIe lanes, BAR/IOMMU, 450-600 W passive-card airflow) are settled by the operator before accepting hardware.

## 2026-12-28 internal staging refresh (AMD-UP-5)
- **Route check (read-only, 2026-12-28 13:33 UTC):** https://raw.githubusercontent.com/ROCm/rocm-blogs/release/README.md returned HTTP 200. It carries a scheduled-migration notice (archive window 2026-08-07, already past) pointing to an AMD Confluence page for submission process and metadata. The destination and the frontmatter field set are therefore **still unverified**; recheck before any submission. No AMD contact or posting was made.
- **Receipts (all verified to exist in git on 2026-12-28):** stack v14@3be46ad2a (epyc-llama); EIR@44ca23fab (n=5/arm C-2/C-4/C-6, G1 179/179); EIR@8a760c730 (Wave 39 P-UPSTREAM-CPU-1, CPU, 3-rep ABC/CBA/ABC vs upstream 0a59041a3); EIR@651d3eb9d (Wave 40 P-UPSTREAM-GPU-1, 22/22 cells, ROCm 6.4.1 upstream arm vs ROCm 6.2.0 arms); EIR@4c4245c55 (AMD-UP-4 Q8_0 SET_ROWS, n=8/arm, no protocol id).
- **Scope:** Wave 39/40 are observations on this host and fork, not AMD-validated claims. EIR@90c836be1 (DM-LoRA v5 vs v4, :8198) is orchestrator routing context only and is excluded from every article and MI350P claim.
- **Held:** AMD legal clearance (X-2), human independent review and operator text sign-off remain open. Nothing here is submitted.
