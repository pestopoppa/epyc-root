# A6 reviewer-readiness checklist (v14@3be46ad2a) - 2026-12-26

EXTERNAL_PUBLICATION_AUTHORIZED: false
Status: INTERNAL ONLY. Anchored to `a6-aiter-reviewer-readiness-checklist-20261225.md`. Nothing sent, filed or posted.

- [ ] **Scope:** one backend per PR; title carries only `[Perf]`/`[Kernel]`.
- [ ] **Hygiene:** Black, Ruff and clang-format-18 clean.
- [ ] **Self-review:** reviewed revision sha recorded; any new push invalidates the prior self-review, so redo it and update the sha.
- [ ] **Merge:** CI green, required AITER reviewer approval (agent review does not count), squash-merge by maintainers keeps the prefix and DCO line.
- [ ] **Contact:** one AITER area owner from CONTACTS.md at the pinned sha; the agent only drafts, the operator sends; no maintainer broadcast, no cc lists.
- [ ] **AI-assisted disclosure:** disclosure block present and verified in the PR body and commits (see `pr-draft-g1-and-aiter-template.md`).
- [ ] **DCO gate:** human `git commit -s` sign-off by the operator; not currently on any branch.
- [ ] **Outreach gate:** zero external outreach until the operator signs off the final text.

## 2026-12-28 v14@3be46ad2a + v14.1-rc2@3c53936fc Internal Readiness Addendum
- **EXTERNAL_PUBLICATION_AUTHORIZED:** `false` (zero upstream outreach or PR creation).
- **Verified locally (2026-12-28):** internal staging anchored to `v14@3be46ad2a` + `v14.1-rc2@3c53936fc` (`lint_lever_sprawl rc=0`, `0` `Co-Authored-By:` trailers in delta); `ruff 0.17.4` installed on host; `black` and `clang-format-18` confirmed absent on host (flagged explicitly for the isolated ROCm `>= 6.3` container gate under `A3`/`A4`).
- **Companion checklist:** `docs/reports/amd-upstream/a6-aiter-reviewer-readiness-checklist-20261225.md` (area-owner single-contact outreach protocol, self-review invalidation rule on new pushes, squash-merge + AITER reviewer approval gate).
