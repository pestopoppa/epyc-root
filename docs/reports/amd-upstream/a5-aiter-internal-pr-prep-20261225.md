# A5 AITER internal PR prep (Operator Round-1) - 2026-12-25

EXTERNAL_PUBLICATION_AUTHORIZED: false
Status: INTERNAL ONLY. Nothing committed, signed, pushed, filed, or posted. No auto-submission.
Pin: ROCm/aiter `20a190cee` (main, 2026-12-24). Re-pin at submission time. Sources: A1/A2 census, `pr-draft-g1-and-aiter-template.md`, `aiter-issue-draft.md`.

## 1. Scope and rules
- No AITER operator is selected today (scout verdict: all candidates belong in llama.cpp). This is a template, to open only after maintainers answer the gfx90a scope questions (issue draft Q1-Q3, Q7).
- GGUF quant formats (Q8_0, Q4_K, IQ4_XS, MXFP4) STAY in llama.cpp. No repack path is proposed for AITER.
- Any AITER candidate is strictly limited to AITER-native tensor layouts (separate scale tensors, AITER-defined group sizes). No ggml block structs.
- ONE backend per PR (Triton/Gluon = one; HIP, ASM, CK, OPUS, FlyDSL each separate). Stack dependent changes.
- Title: author adds the type prefix `[Perf]` or `[Kernel]`; component tags (e.g. `[Triton/Gluon]`) are added by automation. Do not hand-add them.
  Example: `[Perf] <one-line change>`.
- Static census only so far: no AITER build/run on this host (ROCm 6.2.0, below the 6.3 needed). gfx90a is gated in places (a16wmix MoE `s_waitcnt`, block-scale GEMM, Triton unified-attention prefill).

## 2. PR body template (fill only with measured facts)
```markdown
[Perf|Kernel] <title>

## Summary
<one sentence; backend: exactly one of Triton/Gluon | HIP | ASM | CK | OPUS | FlyDSL>
## Motivation
<link to maintainer-agreed issue; none yet - do not open without it>
## Changes
<files; one backend only; AITER-native layouts only>
## Performance (if applicable)
PENDING_ROCM_6_3_ISOLATED_BUILD - no numbers exist. Fill only: device, ROCm, SHA, clocks, n runs, ABBA or not.
## Testing
- [ ] Unit tests added/updated (op_tests/)
- [ ] Performance benchmarks run
- [ ] Tested on MI250X   (tick only if run)
- [ ] Tested on MI300X   (tick only if run)
MI210 (gfx90a) runs are neither box: list separately, explicitly.
## Documentation / Dependencies / Breaking Changes
<per repo template>
## PR Self-Review
### Reviewed revision: <commit sha>
### Behavior and intent
### Validation and unverified scope: gfx942, gfx950, ROCm >= 6.3 (until run), numerical equivalence to ggml formats (not proven)
### PR-specific question
### Changed op tests
## AI assistance
<operator-written disclosure; see section 4>
```

## 3. Formatting and local check checklist
| Check | Command / note | Result |
|---|---|---|
| Black | repo-pinned version per CONTRIBUTE.md at pinned SHA (re-read) | PENDING |
| Ruff | repo-pinned version (re-read) | PENDING |
| clang-format-18 | on changed C/C++/HIP files | PENDING |
| `op_tests/` correctness (`checkAllclose`) | atol/rtol, shapes, dtypes: PENDING_ROCM_6_3_ISOLATED_BUILD | PENDING_ROCM_6_3_ISOLATED_BUILD |
| `op_tests/` `perftest` | us/iter, baseline vs patch: PENDING_ROCM_6_3_ISOLATED_BUILD | PENDING_ROCM_6_3_ISOLATED_BUILD |
| CI gates (Black, Ruff, dependency check, Aiter Test Gate) | run by CI after human opens PR | N/A until opened |
Rule: never fabricate or estimate numbers. An empty cell stays labelled PENDING_ROCM_6_3_ISOLATED_BUILD.
Isolated build needs a ROCm >= 6.3 container; building it is operator-gated (host stays on 6.2, no production upgrade).

## 4. Human-only gates (operator)
- [ ] DCO: operator runs `git commit -s` personally; certifies right to submit under AITER's MIT licence. The agent does not sign.
- [ ] AI-assisted code disclosure: operator re-reads current CONTRIBUTE.md (no AI policy line found by grep at the pin), decides wording, and verifies the disclosure block matches what was actually AI-assisted.
- [ ] Operator creates the fork branch, opens the PR, and answers review. No auto-submission; no external publication.
- [ ] Duplicate PR/issue sweep (`is:open`, gfx90a/MI210/MMVQ - the MMVQ PR query was incomplete) re-run at submission.
- [ ] Every unticked box in the PR template reflects a run that did not happen.

## 5. 2026-12-28 Baseline & Tooling Verification Addendum (INTERNAL ONLY)
- **EXTERNAL_PUBLICATION_AUTHORIZED:** `false` (zero upstream `git push`, PR opening, or external outreach).
- **Internal baseline anchor:** production `v14@3be46ad2a` (untouched) and staged pure-CPU/unified candidate `fork:experimental/v14.1-rc2@3c53936fc` (`v14.1-rc1@f3dc98099` + `dflash.fc_norm@e123eac2d`, `lint_lever_sprawl rc=0`, `414` levers, `0` `Co-Authored-By:` trailers in `f3dc98099..3c53936fc`; `Assisted-by:` trailer convention ready for operator submission).
- **Host formatter/lint census (2026-12-28):** `ruff 0.17.4` present (`/usr/local/bin/ruff`); `black` and `clang-format-18` `NOT_FOUND` on production host -> must execute inside the operator-gated isolated ROCm `>= 6.3` container prior to external PR opening (never modify production host ROCm 6.2.0).
- **Remaining external/human-only gates (tracked separately under `[ ] A3`, `[ ] A4`, and operator D2/D3):** ROCm `>= 6.3` isolated build + `op_tests/` execution (`A3`/`A4`), maintainer response to gfx90a issue draft, operator personal DCO `git commit -s`, and operator-authored AI disclosure wording (`D2`).
