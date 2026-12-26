# D2 CPU sparse-prefill PR draft (internal staging) — v14@3be46ad2a

EXTERNAL_PUBLICATION_AUTHORIZED: false
Date: 2026-12-26. Anchor: v14@3be46ad2a (MI210 gfx90a + EPYC Zen 5). Source: handoffs/completed/llama-cpp-dsa-contribution.md (stub; body folded into the v7 kernel-techniques track, which is not present in this worktree, so D2 details below are unverified against it).

## Context
- Generic DSA landed upstream via #23346; D2 is the remaining CPU sparse-prefill perf sub-track.
- The former GLM-5.2 target was dropped in the 2026-10-29 audit. **The supported model target must be confirmed before any live profiling.**

## Design / profiling gate checklist
- [ ] Supported DSA model target confirmed and recorded
- [ ] Design note: indexer top-k selection, sparse attention over selected KV, CPU prefill batching
- [ ] Baseline vs upstream HEAD (not a stale fork), with threads/np/ctx/metric/workload stated for every number
- [ ] Correctness: KLD or logits parity vs dense reference
- [ ] Profiling pinned off the production GPU queue; roofline check (bandwidth vs compute)
- [ ] Reviewer-readiness checklist and upstream contribution rules re-read

## PR body skeleton
Summary / motivation / design / correctness / perf (n and shape stated) / limitations / testing.

## AI-assisted disclosure (draft, operator sign-off required)
**AI-assisted disclosure (draft, operator sign-off required):** Analysis, drafting and measurements for this item were AI-assisted (Claude, Anthropic) under operator direction on v14@3be46ad2a. The human author reviewed, reproduced and takes responsibility for every claim before any external use. No text here is final.

## Sign-off boundary
- Final PR text needs operator text sign-off.
- DCO (Signed-off-by) must be added by the human author only; the AI does not sign off.
- No filing, push, or comment upstream until both are given.
