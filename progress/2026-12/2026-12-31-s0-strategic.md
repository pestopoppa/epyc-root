# S0 Strategic Coordinator Progress — 2026-12-31

### Live Production Wins on Ossified E24/E25 Stack (`EO@7e4d504cd`)
- **`T3` Pareto record `T3 #1998`:** `q=1.819`, `181.4 q/hr` (`+23.2%`), `110.0 gp q/hr`, `r=1.000`, `T3 HV=149.48`.
- **E24/E25 `T2` quality record `T2 #2009`:** `310/500`, `q=1.875`, `198.8 q/hr`, `124.3 gp q/hr`, `r=0.992`; strictly beats `T#1980` (`307/500`, `q=1.872`, `180.2 q/hr`).
- **Rot-91 `T1` peak `T1 #2011`:** `delegation.ds41f_concise_effort=19`, `q=1.812`, `T1 HV 169.33->188.33`; promoted to binding `T2 #2012` (`50/200` @ 66% in-flight).
- **Cohort-rotation admission bug:** confirmed eliminated live (`T#2002/#2004/#2005` cleanly dominated).

### Forensic Root-Cause Audit + Push to `origin/main` (`EO@3a3bb3985`)
- Verification: `366/366` pytest PASS, `0` ruff. Staged for clean post-T4-probe cutover; zero server restart.
- **Long-doc prose misrouting:** bare `\bimplement\b` in `_CODE_WRITING_OR_FIXING_RE`, ordered before `_should_keep_long_doc_on_frontdoor`. Eliminated `10/25` `needle_parameterized`, `76/504` `zeroscrolls`, and `135/503` `longbench` misroutes onto `:8083` (`74-325 tok/s`) instead of `:8070` (`3,327-3,628 tok/s`). `0` collateral across `7,281` coding pool items.
- **CJK-aware `_conservative_prompt_tokens`** (`0.68 ms` on 1.9M chars) + `_frontdoor_fits_context` guard: prevents Chinese `longbench` overflows past `65,536` tokens on `:8070`.
- **Verbatim identifier preservation:** `_CONCISE_HINT` + `<0.4 ms` fail-safe `_restore_dropped_identifier_prefix`. Recovers `3/3` `T#2009` `ruler` prefix drops (`10/13 -> 13/13`, `0/502` false edits).
- **`:8083` 27B prefill cliff (root-caused vs `EIR@a65fd97cf` `gpu_qwen38_27b_q8_0_v14.json`):** running with `-b 512 -ub 512` (matrix `2048/2048` = `1,263.9 tok/s` np1 / `830.8` np4) plus `--prefill-budget-target-ms 150`, which clamps to the 64-token floor under concurrent decode -> `74-325 tok/s` live. Queued for post-soak `v14.2.4` cutover.
- **Pending cutover note:** persist `reasoning_runaway_retry=true` in `clean_wave2_runtime_flags.json` at post-T4 cutover so AutoPilot uvicorn reloads keep `MF-RR-1` active.
