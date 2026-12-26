# PR drafts: G1 upstream boundary + AITER PR template (A5) — NOT SUBMITTED

**Human-only steps (operator):** DCO sign-off (`git commit -s`), AI-assistance disclosure decision, creating the fork branch, opening the PR, responding to review. Nothing here was committed, signed, pushed, or filed.

## Part 1. G1 — llama.cpp upstream patch boundary (the only candidate with a durable receipt)
**Target repo:** ggml-org/llama.cpp (MIT). **Not an AITER change.**
**Single file in scope:** `ggml/src/ggml-cuda/set-rows.cu` (+~117 lines for the W32 kernel and dispatch, per `amd_up4_provenance_audit.json`). Out of scope: `inkling2-fuse.cu`, `mmq-q8-mf.cu` (fork-only files), `mmvq.cu`, and everything else in source commit `97873eae1`.
**Gated diff on file:** `epyc-inference-research` `data/amd-up4-20261204/amd_up4_gated_upstream.diff` (136 lines; hunks at `@@ -119` and `@@ -318`). Dispatch condition in the diff: `cc == GGML_CUDA_CC_CDNA2 && ggml_nelements(src0)/QK8_0 <= 6144`. The env-var knob used in the ABBA run (`GGML_HIP_SET_ROWS_Q8_0_W32`) is **not** in the gated diff; the gate is hard-coded.
**Provenance:** fork-owner authored; warp-parallel rewrite of upstream `quantize_f32_q8_0_block`; audit verdict PASS; no copyright/SPDX/"adapted" strings; no Apache-2.0 introduced.

### Draft PR text (from `pr_summary.md`, EIR@4c4245c55/59dfe3018)
> **HIP: use a 32-lane Q8_0 SET_ROWS kernel on CDNA2 for up to 6144 blocks**
>
> Use a 32-lane Q8_0 set-rows kernel for up to 6144 quantization blocks on gfx90a. Larger inputs keep the existing kernel because MI210 measurements show a crossover.
>
> MI210 (104 CUs), 78 shapes, bit-exact ABBA measurements; delta is W32 relative to W64: 8-6144 blocks: -60.23% to -1.99% (W32 faster on all measured shapes); 8192-32768 blocks: +0.68% to +117.11% (W32 slower on all measured shapes). No measurements between 6144 and 8192 blocks; the gate conservatively uses 6144.
>
> AI usage disclosure: **[OPERATOR DECIDES wording; the existing summary says "Codex assisted with the patch and this description"]**

### G1 evidence (what exists / what does not)
| Item | State |
|---|---|
| Bit-exact ABBA, ROCm 6.2.x, MI210 | recorded: `amd_up4_rocm624_abba_receipt.json` (row AMD-UP-4, 2026-12-04, worktree head `32a68f07aa52`, ABBA x4, separate processes per arm, 16 identical dst sha256 `f083ab55...56cdd`, 30 shapes) |
| 78-shape crossover | `mi210_w32_crossover_78shapes.txt` (columns dh nh ne0 nr blocks W64_us W32_us delta%) |
| Build on a clean upstream checkout with ROCm >= 6.3 | **not done** (host ROCm 6.2.0; upstream needs >= 6.3) |
| Re-measure on current upstream master | **not done**; numbers are from the fork at ROCm 6.2.x |
| End-to-end decode effect | earlier notes show ABBA decode/prefill moves with n_rows; no clean e2e receipt cited here, so **no e2e claim** |
| Search for duplicate upstream PRs | **not done for llama.cpp** (this wave covered ROCm/aiter only) |
| llama.cpp contribution/AI policy re-read | **not done** |

### G1 gates before opening
1. Clean upstream build under ROCm >= 6.3 (container or other host; production stack is not upgraded for this).
2. Re-run correctness (`test-backend-ops` SET_ROWS Q8_0) and the ABBA on that build; replace the numbers above if they differ.
3. Duplicate PR search in ggml-org/llama.cpp (SET_ROWS, Q8_0, CDNA2).
4. Operator reads the current llama.cpp CONTRIBUTING/AI policy and decides disclosure; DCO if required by the project.

## Part 2. AITER PR template (for any future AITER patch — none is selected)
Source: `CONTRIBUTE.md` and `.github/pull_request_template.md` at AITER `20a190cee1504c7d1a169de1feda4c536f9d1423`.
**Rules read there:**
- One backend per PR (Triton/Gluon count as one; HIP, ASM, CK, OPUS, FlyDSL are separate); stack dependent changes.
- Title: you add the type prefix (e.g. `[Perf]`, `[Kernel]`); component tags are added by automation. Example in guide: `[Triton/Gluon] [Perf] Optimize RMSNorm for MI300X using vec16 loads`.
- Formatting: `black`, `ruff`, `clang-format-18` (guide pins black 26.10.1, ruff 0.16.0 at this SHA); checks include Black, Ruff, repository dependency and Aiter Test Gate.
- DCO: `git commit -s`; certifies you may submit under AITER's MIT license.
- Template checklist includes "Tested on MI250X" / "Tested on MI300X"; an MI210 (gfx90a) run is neither, so state it explicitly and do not tick boxes you did not run.
- AI-assistance: no AI-specific policy line found in `CONTRIBUTE.md` by grep; re-check at submission.

```markdown
## Summary
<one sentence; backend: [one of Triton/Gluon|HIP|ASM|CK|OPUS|FlyDSL]>
## Motivation
<link to the maintainer-agreed issue; do not open without an answer to the gfx90a-scope question>
## Changes
<files; one backend only>
## Performance (if applicable)
<only measured numbers; state device, ROCm, SHA, clocks, n runs, ABBA or not>
## Testing
- [ ] Unit tests added or updated
- [ ] Performance benchmarks run
- [ ] Tested on MI250X   (tick only if run; MI210 results listed separately)
- [ ] Tested on MI300X   (tick only if run)
## Documentation / Dependencies / Breaking Changes
<per template>
## PR Self-Review
### Reviewed revision: <commit sha>
### Behavior and intent
### Validation and unverified scope: <list everything not run: gfx942/gfx950, ROCm >= 6.3 ...>
### PR-specific question
### Changed op tests
```
**Status:** no AITER operator is selected (scout verdict: all candidates belong in llama.cpp). Open this template only after maintainers answer the gfx90a questions in `aiter-issue-draft.md`.

## v14@3be46ad2a refresh and AI-assistance disclosure (2026-12-26, INTERNAL DRAFT)
EXTERNAL_PUBLICATION_AUTHORIZED: false
- **Production stack reference:** v14@3be46ad2a (MI210 + EPYC Zen 5 live cutover complete 2026-12-26, 9/9 endpoints verified). Refresh any stack pin in this draft to it.
- **Disclosure draft (per operator Round-2 directive; wording needs operator sign-off):**
  > AI-assisted development disclosure: this change was developed with AI assistance (Claude, Anthropic). The code, measurements and text were reviewed and are submitted by a human contributor, who takes responsibility for them and has signed off under the DCO.
- **Gate:** external submission is strictly gated on final operator text sign-off plus a human DCO sign-off (`git commit -s` by the operator). Not currently on any branch; nothing is committed, filed or posted.
