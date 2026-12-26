# Review: first-mi210-article-draft.md + reusable evidence package (L293 + L305)

**Reviewer:** an AI agent (Claude) working from the files only. This is a technical/editorial screen, **not** a human independent review and not AMD legal clearance. Nothing was published or sent.

## 1. Technical re-check of the draft (arithmetic, no re-measurement)
| Claim in draft | Re-derived | Result |
|---|---|---|
| Default mean at 128k = 18.83 | (18.95+18.71)/2 = 18.83 | OK |
| Head-major mean at 128k = 30.455 | (30.09+30.82)/2 = 30.455 | OK |
| +61.7% | 30.455/18.83 - 1 = 61.7% | OK |
| Arms do not overlap (18.95 < 30.09) | true | OK |
| 1215.3 GB/s = 84.8% of 1433.34 copy probe | 84.79% | OK |
| 1215.3 = 74.2% of 1638 datasheet; 1433.34 = 87.5% | 74.2%, 87.5% | OK |
Not re-checkable here: the underlying receipts (draft cites `article-claim-ledger.md` Part 0 IDs C-1..C-4; the ledger was not re-audited line by line).

## 2. Findings
| # | Severity | Finding | Required action |
|---|---|---|---|
| 1 | blocker for live publication | Every number is from fork build `48b191b4c` (lineage C27-r20-GPU), n=2 per arm, not v13.1 (`b50185a54`). The draft itself says R1 re-run (n>=5, `P-GPU-1`) precedes submission. | **Pending v13.1 n>=5 rerun.** Do not publish before it; then replace the table and re-run the arithmetic above |
| 2 | blocker | Correctness (mean KLD 0.000000, same-top-p 100%) comes from a handoff narrative, not a stored JSON (draft §5 says so). | Re-run and store JSON, or drop the sentence |
| 3 | major | Draft §2 lists unrecorded settings (`-ngl`, `-ub`, flash-attn, clocks). | Record in the rerun |
| 4 | major | No upstream baseline; fork-to-fork only; ROCm 6.2 vs upstream >= 6.3. Draft states this; keep it in the abstract (it is). | keep |
| 5 | major | Public-name inconsistency: draft names "PestoPoppa Inference Lab"; the 2026-12-08 ledger notes the README still uses an internal "AMD AI Lab" name publicly. | Operator picks one name before any outreach; avoid implying AMD affiliation |
| 6 | minor | Hardware: README says 2x MI210; receipts show one device. Article says one MI210, which is the verifiable statement. | keep "one MI210" |
| 7 | minor | Backlog item 2 (SET_ROWS gate) now has a 78-shape crossover file (EIR@59dfe3018) but still lacks a ROCm >= 6.3 build. | note, no change to article 1 |
| 8 | minor | Draft cites the contact address `ai_dev_program@amd.com` with "re-check address". | not verified here; operator re-checks before any email |
Claim-ledger discipline: draft maps numbers to ledger IDs and excludes throughput-matrix and v10-to-v11 claims (Part E). No "x-times faster than upstream" language found in the draft.

## 3. Licence review
| Material | Licence | Note |
|---|---|---|
| llama.cpp (incl. any G1 hunk) | MIT (`LICENSE`, "The ggml authors") | stays MIT; upstream contributions are submitted under it; the DCO certifies the right to do so |
| ROCm/aiter | MIT (AMD copyright, file read at pin `20a190cee...`) | any AITER patch is MIT; AITER DCO text says contributor certifies right to submit under MIT |
| First-party prose/data in `epyc-root` (article draft, reports, receipts) | **MITNC-1.0** (`LicenseRef-MITNC-1.0`, "MIT + NO CLAUDE") in the `epyc-root-main` view per its README/LICENSE; README states relicensing is prospective only | the checkouts differ: `/mnt/raid0/llm/epyc-root/LICENSE` still reads plain MIT, `views/epyc-root-main/LICENSE` reads MITNC-1.0. Confirm which is current before publishing a bundle |
| Third-party material | its own terms (`THIRD_PARTY_NOTICES.md`) | excluded from the MITNC grant |
| Vendored AITER `.co` binaries in `3d9acf320` | not reviewed; AITER itself is MIT, binaries unaudited | do **not** ship them in the bundle |
Implications: (a) the evidence bundle should carry a README stating which licence covers each directory; an MIT-licensed upstream patch must not inherit MITNC terms, so a PR contains only the MIT-licensed hunk and no first-party prose; (b) the MITNC "Excluded Party" clause is the operator's policy: publishing the article/bundle to a venue that requires MIT/CC terms may be incompatible, which is an operator/legal question, not decided here; (c) llama.cpp stays MIT regardless of the main repo licence.

## 4. Authorship and AI disclosure
- Commit `97873eae1` is fork-owner authored per the provenance audit; `pr_summary.md` already states "Codex assisted with the patch and this description" and "Written with Codex".
- Article draft and reports were produced with AI assistance in this workflow; authorship line and disclosure wording are the operator's call.
- AITER `CONTRIBUTE.md` (grep) has no AI-specific policy text; llama.cpp and ROCm Blogs AI/disclosure policies were **not** checked. Recommend disclosing AI assistance in every external submission regardless; check each venue's current policy at submission.
- DCO: only the human contributor can certify it.

## 5. Evidence package (L305) review
Layout and pins in `portable-evidence-bundle.md` are consistent with the sources. Gaps: no per-cell wall time, no clock/power telemetry in receipts, no ROCm runner in the PR corpus, path scrub needed in the ABBA receipt, licence statement per directory missing. Production-era discipline: everything cites `b50185a54` (v13.1) or says otherwise; v14 branches are not used as upstream evidence; CPU microbenchmarks predating 2026-11-29 are excluded.

## 6. Verdict
- L293: **do not close.** Agent screen done; still needs a human independent reviewer, v13.1 n>=5 rerun, stored correctness JSON, AMD legal clearance for ROCm Blogs, and the venue AI-policy check.
- L305: package plan is complete; **close only after** the operator accepts this agent review as the "independent review" (decision D6) and the scrub/licence README exist. Otherwise keep open.

## 7. 2026-12-25 Round-2 Operator Policy & v14@3be46ad2a Refresh
- (a) Operator Round-2 A1 ruling: AI-assisted disclosure is MANDATORY across all public-facing artifacts. The article draft and publication brief now carry an explicit disclosure block.
- (b) EIR@44ca23fab closes the prior n>=5 re-run and raw-data plot gap (finding 1 and the plot gap) against v14@3be46ad2a: C-2/C-4/C-6 at n=5/arm with `fig1_mi210_kv_head_major_v14_n5.png` and `fig2_mi210_q8q8_vs_q8q4_and_bw_ceiling.png`; G1 `set-rows.cu` 179/179 PASS plus `g1_pr_draft.md`. Findings 2 (stored correctness JSON), 5 (public name), AMD legal clearance and venue AI-policy checks are unchanged and still open.
- (c) Remaining external-release gate: final human operator text review and sign-off before any external publication or submission. This remains an AI screen, not a human independent review. Nothing has been published.

## 8. v14@3be46ad2a stack reference and disclosure draft (2026-12-26, INTERNAL)
EXTERNAL_PUBLICATION_AUTHORIZED: false
- **Stack reference:** v14@3be46ad2a (MI210 + EPYC Zen 5 live cutover complete 2026-12-26, 9/9 endpoints verified).
- **Disclosure draft (operator Round-2 directive):**
  > AI-assisted development disclosure: this work was developed with AI assistance (Claude, Anthropic). A human reviewed the text, code and measurements and is responsible for them.
- **Gate:** any external submission or publication needs final operator text sign-off and a human DCO sign-off. This remains an AI screen, not a human independent review. Nothing has been posted or filed.
