# A6 AITER reviewer readiness checklist - 2026-12-25

EXTERNAL_PUBLICATION_AUTHORIZED: false
Status: INTERNAL ONLY. Companion to `a5-aiter-internal-pr-prep-20261225.md`. Nothing sent or posted.

## 1. Self-review and baseline verification (before any human review)
- [ ] Reviewed revision recorded (commit sha) in the PR Self-Review section.
- [ ] **Any new push invalidates the prior-revision self-review.** Re-run every item below and update the sha after each push.
- [ ] Rebased on current AITER main; pin re-recorded (was `20a190cee`).
- [ ] Baseline measured on unpatched main on the same device, ROCm, clocks; baseline numbers present or PENDING_ROCM_6_3_ISOLATED_BUILD.
- [ ] One backend only; title carries only `[Perf]`/`[Kernel]` (component tags are automated).
- [ ] Black, Ruff, clang-format-18 clean (versions per repo guide).
- [ ] `op_tests/` `checkAllclose` and `perftest` run, or explicitly labelled PENDING_ROCM_6_3_ISOLATED_BUILD. No invented numbers.
- [ ] Unverified scope listed (gfx942, gfx950, ROCm >= 6.3, GGUF equivalence).
- [ ] Hardware boxes ticked only if run (MI210 is not MI250X/MI300X).
- [ ] No ggml block formats leaked into AITER code; AITER-native layouts only.
- [ ] DCO (`git commit -s`) and AI-assistance disclosure done by the human operator.

## 2. Merge and approval gate
- [ ] CI green: Black, Ruff, dependency check, Aiter Test Gate.
- [ ] Required AITER team reviewer approval obtained (reviewers per REVIEWERS.md/CONTACTS.md at the pin). Agent review does not count.
- [ ] All review threads resolved; each fix push followed by a refreshed self-review (see section 1).
- [ ] Squash-merge by maintainers; final squashed title keeps the `[Perf]`/`[Kernel]` prefix and DCO line.
- [ ] Operator, not the agent, merges or requests merge.

## 3. CONTACTS.md area-owner outreach protocol
1. Read CONTACTS.md at the pinned SHA; pick the single owner for the touched area.
2. Contact the targeted owner only. Never broadcast, cc lists, or mass-mention.
3. Operator sends it from their own account; the agent drafts only.
4. Escalation: if no response after 1 week, one follow-up to the same owner, then the next listed contact for that area. No earlier nudges.
5. Evidence-based only; no claims without receipts; no implied AMD affiliation.

Short message template (operator-coordinated):
> Hi <owner>, we are preparing a small `<backend>` change to `<op>` for gfx90a (MI210). Context: <issue link>. Evidence so far: <measured facts with device, ROCm, sha, or "numbers pending an isolated ROCm 6.3 build">. Not yet verified: <list>. Would you be the right reviewer, or can you point us to one? Happy to run specified op_tests on MI210.

## 4. Open dependencies
Maintainer answer on gfx90a scope (issue draft Q1-Q3, Q7); ROCm >= 6.3 container (operator-gated); decisions D2 (DCO/disclosure) and D3 (issue filing) in the decision packet.
