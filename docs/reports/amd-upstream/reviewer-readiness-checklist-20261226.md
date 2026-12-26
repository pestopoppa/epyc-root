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
