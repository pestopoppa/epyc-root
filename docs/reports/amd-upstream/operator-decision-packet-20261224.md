# Operator decision packet — AMD upstream (2026-12-24)
Only genuine decisions. Everything else (drafts, pins, duplicate search) is done. Nothing was filed, emailed, signed, or committed.

| ID | Decision | Recommendation | Unblocks |
|---|---|---|---|
| D1 | Publication: approve the v13.1 n>=5 re-run (`P-GPU-1`) of the head-major KV study before any live article | Approve when the GPU queue is empty (host rows wait for it); article stays local until then | L293, article route |
| D2 | DCO sign-off and AI-disclosure wording for the G1 llama.cpp PR | Only you can certify origin. Decide wording; do not open the PR before a clean ROCm >= 6.3 build + re-ABBA (gates in `pr-draft-g1-and-aiter-template.md`) | A5 (G1), G1 PR |
| D3 | File the AITER question issue from your own account | Optional, low risk: pinned SHA and duplicate check are done; re-run MMVQ PR search and read the issue template first | L303 follow-on |
| D4 | External AMD contact: `ai_dev_program@amd.com` (sponsor/blog route) and `devcloudrequests@amd.com` (cloud access). Addresses are from the draft and **unverified**; re-check them | Send nothing until D1 and D5 are decided; wording must not imply AMD affiliation or promise numbers | hardware access, ROCm Blogs |
| D5 | Hardware agreement: accept a capped single-device cloud pilot (MI300X and/or MI350X/P) using the bottom-up formula in `portable-evidence-bundle.md` | Pilot cap = measured dry-run `T_cell` x 78 shapes x 16 reps + build; quote only after the dry run. No price is assumed | cross-arch claims |
| D6 | Is an AI-agent review acceptable as the "independent review" for L305, or do you want a human reviewer? | Human reviewer for L293 (publication); agent review acceptable for L305 (package) | L293, L305 |
| D7 | Licence question: confirm which of `epyc-root` (plain MIT) vs `epyc-root-main` view (MITNC-1.0) governs the bundle, and whether MITNC-1.0 is acceptable for the target venue | Ship the bundle with a per-directory licence README; keep upstream hunks MIT | bundle release |

## Closure recommendations (also in `verdicts.json`)
| Row | Verdict | Why |
|---|---|---|
| AMD-UP-0 | close | ledger landed EIR@35962408d; note hardware count (2x vs 1) stays unreconciled |
| AMD-UP-3 | close | scout verdict: no root-cause library fix; AITER duplicate search now done; other repos need none because no change is proposed |
| AMD-UP-4 | close (review scope) | provenance, MIT licence, arch guard, bit-exact ABBA and 78-shape crossover are on file; the G1 PR build gate is tracked in A5 |
| A1 | close with split | static census at pinned SHA done; the build/execute test on ROCm >= 6.3 is a new operator-gated box |
| A2 | close | paper map complete; mismatch resolution per the box: keep quant formats in llama.cpp; numerical equivalence not proven |
| A5 | close as template | template + G1 boundary written; no AITER candidate; G1 PR waits on D2 and a clean build |
| L248 | keep open | formula and known inputs done; `T_cell`/build hours unmeasured (needs a dry run) |
| L251 | keep open | layout, pins and recipe done; scripts and clock/power telemetry not yet implemented |
| L293 | keep open | human review + v13.1 rerun + AMD legal pending |
| L303 | close | issue drafted with pinned SHA, duplicate check, evidence, dependencies; not filed |
| L305 | conditional | close after D6/D7 and the scrub README |
| L308 | close on delivery | this packet; owners flip the checkboxes (no repo was edited) |
