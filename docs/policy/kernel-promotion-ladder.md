# Kernel Promotion Ladder (6-stage)

Box: KRN-ASSAY-6STAGE-PROMOTION-LADDER-1. Inspired by Assay (arXiv:2612.31832).
Principle: **agents propose, code disposes.** A kernel is promoted only by the
deterministic validator `scripts/champion/assay_promotion_gate.py` reading a JSON
receipt. Gates run cheapest-first; the first failing stage stops cost escalation
(all stages are still reported). Isolated speedups never override a later stage.

## Stages

| # | Stage | Pass condition | Fail verdict |
|---|-------|----------------|--------------|
| 1 | Numerical correctness and artifact integrity | TBO/parity pass; KLD <= `kld_ceiling`; SHA256SUMS verified; linkage ok; zero forbidden models | REJECT |
| 2 | Isolated microkernel + VRAM/KV-cache reservation guard | free KV-cache VRAM shrink <= `max_kv_vram_regression_mib` (default 256 MiB) | REJECT |
| 3 | Model-level throughput and quality | per-role tok/s non-regression (GateSight / DFlash2 / KVPCSPL2 roles), quality ok | REJECT |
| 4 | Concurrent multi-server stack contention | np>1 throughput non-regression and headroom >= `min_headroom_mib` under live co-residency | HOLD |
| 5 | Fixed-policy E2E verified goodput | sealed baseline AutoPilot policy on candidate kernel: `G_fixed >= G_base * (1 - tol)` | REJECT |
| 6 | Re-optimized-policy E2E verified goodput | AutoPilot re-optimized on candidate: `G_reopt >= G_fixed` | HOLD |

Missing required stage data is HOLD (never PASS). Stage 5-6 are optional in
`pre_cutover`, mandatory in `full_thesis`.

## Stage 2 rationale (the Assay failure mode)

A kernel can be +10% faster in isolation yet -55% E2E because it silently
reserves workspace that shrinks free KV-cache VRAM (fewer slots/context, more
eviction). Stage 2 therefore compares free KV VRAM, baseline vs candidate, on
the same host/config. Shrink above the ceiling is REJECT regardless of isolated
speedup. A waiver is accepted only with a non-empty `justification` **and**
a measured `net_e2e_gain_pct > 0`.

## Derived quantities (Stages 5-6)

- Architectural adaptation bonus: `Delta_5_6 = G_reopt - G_fixed`.
- 2x2 factorial (A=baseline kernel/baseline policy, B=candidate kernel/baseline
  policy... as recorded in the receipt): `I = G_D - G_B - G_C + G_A`.
  With per-task paired score lists the validator reports the mean `I` and a
  deterministic seeded bootstrap 95% CI (percentile, default 2000 resamples,
  seed 20261229). `I` is significant when the CI excludes 0.

Receipt cell convention: A = old kernel / old policy, B = new kernel / old
policy, C = old kernel / re-optimized policy, D = new kernel / re-optimized policy.

## Promotion vs attribution

- **Promote to production**: Stages 1-4 PASS plus Stage 5 non-regression
  (mode `pre_cutover`), or staged shadow rollout while Stage 5 is pending.
  Verdict PROMOTE.
- **Full thesis attribution** (claiming the kernel *and* its co-adapted policy
  cause the gain): Stages 1-6 PASS plus factorial interaction `I` reported with
  CI (mode `full_thesis`). Promotion does not require `I > 0`; attribution
  claims do.

## Verdicts and exit codes

PROMOTE (exit 0); HOLD (missing/insufficient evidence or contention; exit 1);
REJECT (correctness, VRAM theft, or goodput regression; exit 1). REJECT beats
HOLD. Output is JSON with `verdict`, `failing_stages` (codes like `S2_KV_VRAM`),
per-stage detail, `delta_5_6`, and `factorial`.

## Usage

    python scripts/champion/assay_promotion_gate.py receipt.json --mode pre_cutover
    python scripts/champion/assay_promotion_gate.py receipt.json --mode full_thesis

Receipt schema: see module docstring of the validator.

## Independent audit and dependency fingerprint (S7/S8)

Optional receipt blocks, enforced whenever present (or always with
`--strict-audit`, where absence is HOLD); omitting them keeps legacy receipts valid.

- **S7_INDEPENDENT_AUDIT** (REJECT): runner-owned wall clock must not exceed the
  candidate's self-reported timer by more than `max_timer_skew_pct` (5%);
  throughput on protected unseen prompts must not regress beyond the limit
  (catches cached answers); the actual timed output tokens must be rescored by
  the original engine (identical token sha256/count, KLD <= ceiling).
- **S8_DEPENDENCY_FINGERPRINT** (REJECT): `declared` vs `current` tuple of
  shape/cache/concurrency/dtype/graph; any changed key must appear in
  `loo_revalidated` (selective leave-one-out rerun) or the receipt is stale.
