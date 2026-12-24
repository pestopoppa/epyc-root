# Portable evidence bundle (L248 + L251)

Combines three existing durable sources into one credential-free layout. Nothing was copied, re-run, or measured for this document; it is a packaging plan with pins. No hours or prices are asserted.

## 1. Sources and what each contributes
| Source | Date | Content | Use |
|---|---|---|---|
| EIR@58d928857 | 2026-12-16 | `scripts/analysis/hip_pr_bench_corpus.py`, `spec_cache_identity_parity.py`; `data/2026-12-16/AMD-UP-HIP-PR-BENCH-CORPUS-1.json`, `SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1.json`; two unit tests (14 passed per commit subject) | portable harness + offline PR-gold corpus |
| EIR@35962408d | 2026-12-24 | `data/amd-upstream-contribution-20261224/` : `CONTRIBUTION_LEDGER.{md,json}`, `LIBRARY_RUNTIME_SCOUT.md`, `PROVENANCE_AND_LICENSE_REVIEW.md`; `tests/unit/test_amd_upstream_ledger_20261224.py` | candidate/ownership/license ledger |
| EIR@4c4245c55 | 2026-12-04 | `data/amd-up4-20261204/amd_up4_provenance_audit.json`, `amd_up4_rocm624_abba_receipt.json` | G1 bit-exact ABBA receipt |
| EIR@59dfe3018 | 2026-12-04 | `mi210_w32_crossover_78shapes.txt`; `v12_e2a55dea8_q36_reg_d1k.json` | 78-shape W32 crossover; v12 non-regression JSON (not about G1; **exclude from the AMD bundle** unless the operator wants it) |
Also included from the working tree: `amd_up4_gated_upstream.diff`, `pr_summary.md` (same directory as the 4c4245c55 data in the main checkout).
Limits stated inside the corpus JSON (must be preserved in the bundle README): historical PR gold is not a gfx90a speed claim; patch applicability is not numerical parity; no held-out cohort; the bench harness declined (NVIDIA/CUDA-only) so **no ROCm runner exists in the corpus** (`parity`/`execution` are `not_run`).

## 2. Bundle layout (credential-free)
```
amd-mi210-evidence-<date>/
  README.md                 scope, non-claims, hardware disclosure, licence note
  MANIFEST.sha256           sha256 of every file below (generate at packaging time)
  PINS.json                 {llama_cpp: b50185a545b9a21511a828424ae4be5f69121d56, aiter: 20a190cee1504c7d1a169de1feda4c536f9d1423,
                             rocm: 6.2.0-66, hip: 6.2.41133-dd7f95766, clang: 18.0.0git(roc-6.2.0), python: 3.12.3}
  ledger/    CONTRIBUTION_LEDGER.{md,json}, LIBRARY_RUNTIME_SCOUT.md, PROVENANCE_AND_LICENSE_REVIEW.md
  g1/        amd_up4_gated_upstream.diff, amd_up4_provenance_audit.json, amd_up4_rocm624_abba_receipt.json,
             mi210_w32_crossover_78shapes.txt, pr_summary.md
  corpus/    AMD-UP-HIP-PR-BENCH-CORPUS-1.json, SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1.json
  scripts/   hip_pr_bench_corpus.py, spec_cache_identity_parity.py, run_abba.sh (to be written; see 3)
  reports/   aiter-support-census-and-semantic-map.md, aiter-issue-draft.md
```
Scrub list before packaging: absolute host paths such as `/mnt/raid0/llm/tmp/s1-queue/amd_up4_work/*` in the receipt `dst_sha256` keys (keep the hashes, replace the paths with `run_<id>`); no tokens, env files, hostnames, user names or private URLs; the 4c4245c55 receipt `worktree_head` is a fork SHA, so state the fork in README rather than linking a private remote.
Licence: llama.cpp-derived material is MIT. First-party prose/data in the main repo: see the licence review (MIT vs MITNC-1.0).

## 3. Execution recipe on a fresh MI-series box (to be implemented; not run)
1. Pin compilers first: record `rocminfo | grep gcnArchName`, `hipcc --version`, `/opt/rocm/.info/version`; refuse to run if any differs from `PINS.json` unless the run is labelled **version-confounded**.
2. Common-denominator kernels first (Q8_0 SET_ROWS W64 vs W32, same binary, env switch, ABBA x4, separate processes, bit-exact hash compare). Architecture-specific features (FP8/FP4) are profiled separately and only with matching semantics.
3. Record per run: board type, SCLK/MCLK/power (rocm-smi or amd-smi), counters/privileges actually accessible (report what is blocked on cloud instances), CPU restrictions (affinity, SMT).
4. Do not convert HBM peak (MI300X/MI350 spec figures) into promised decode tok/s.

## 4. GPU-hour derivation (bottom-up, symbolic; no numbers assumed)
`H_total = sum over arch a: [ C_a * S_a * R_a * T_cell_a / 3600 ] + H_build + H_profile + H_retest`
- `C` = candidates, `S` = shape/config cells, `R` = repetitions (ABBA positions), `T_cell` = measured wall seconds per cell incl. process start and warm-up.

| Term | Known from receipts | Unknown / must be measured |
|---|---|---|
| Candidates `C` (pilot) | 1 (G1). G2/G3 are `needs-evidence` and enter only the expanded budget | - |
| Shapes `S` | 78 (crossover file); the ABBA receipt lists 30 shape entries | which subset runs on each new arch |
| Reps `R` | ABBA x4 = 16 process runs in the receipt (r1a..r4d, 4 sequences x 4 positions) | - |
| `T_cell` | **not recorded** in the receipt keys (row, date, worktree_head, device, metric, design, bit_exact, dst_sha256, shapes) | measure with one dry run on the target board; the median per-op wall time in the receipt is microseconds, which is not the process wall time |
| `H_build` | - | one ROCm >= 6.3 llama.cpp HIP build per arch; measure |
| `H_profile`, `H_retest` | - | cap as a fraction of the measured pilot; operator chooses the fraction |
| Archs `a` | gfx90a already measured locally (MI210, ROCm 6.2.x); requested: gfx942 (MI300X) and/or gfx950 (MI350X/P) | access type (cloud single-device first; bare-metal only if NUMA/PCIe matters) |

**Pilot (capped) proposal:** C=1 (G1), S = the 78 crossover shapes, R = 16, archs = the requested remote arch(s) only, plus one dry-run cell to measure `T_cell`. Report `H_pilot = (78*16*T_cell)/3600 + H_build` after the dry run; request that value as the cap. **Expanded budget** is conditional on a signal in the pilot (bit-exact + a measurable crossover on that arch) and adds G2/G3. Pricing: none stated; depends on the provider programme and is not guessable.

## 5. Open items
- `T_cell`, build time, clocks/power telemetry: not available; the first remote dry run produces them.
- 2x MI210 target vs one visible device: not reconciled (ledger note); the bundle README must say "one MI210" unless a live inventory proves two.
- The corpus has no ROCm runner; it cannot support any speed claim.
