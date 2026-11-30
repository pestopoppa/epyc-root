# EPYC 9655 (`E22`) & MI210 (`gfx90a`) Experiment-Hygiene Checklist

On-demand checklist (OP-D3 option A). Distills valid `intake-3106` discipline aligned with `MEASUREMENT.md` and `agents/shared/MEASUREMENT_POLICY.md` without installing the raw Zen 2 / GeForce skill verbatim or increasing always-on prompt tokens.

## 1. Hardware Era, Lock & Residency Preflight

- **CPU era (`E22-cpu-membw-ddr5-5600-20261129`):** Run `scripts/session/preflight_membw.sh` pre-run (and post-run on sustained sweeps; `hsmp.py` retired). Floors: q0 24T `>=105 GB/s` (nominal `117.8-124.8`), 96T `>=420 GB/s` (local `539.3`, `--interleave=all` `485.9`), host `DIMMA~F < 85C`. Pre-2026-11-29 CPU timings are cross-era invalid; never reopen DF-interleave/APBDIS/FCLK. Check NUMA page-cache pressure (`--reclaim-stale-cache` when cold-IO testing; note `AG-15`: buffered page cache beats `O_DIRECT` `+45-66%` under memory caps).
- **Mutual exclusion:** Acquire `region-lock` (CPU) or an MI210 window (`docs/guides/agent-workflows/mi210-window-protocol.md`) before compute. Never nest `region-lock` around self-locking tools; never treat SMT-sibling pinning (`96-191`) or `nice 19` as isolation; never let subagents run unlocked compute.
- **Binary & GPU residency:** Production v10 serves from `/mnt/raid0/llm/kernels/production/{cpu,gpu}` (never hardcoded `llama.cpp/build/bin`). Prove contents via `SHA256SUMS` or `strings <lib> | grep <KNOB>` (never `mtime`). Prepend the build's own `LD_LIBRARY_PATH`, run `epyc-inference-research/scripts/utils/verify_ggml_linkage.sh`, and sample non-zero VRAM + KFD process count **during** the run (never `ldd` alone, never post-exit).

## 2. Situation Card, Cost Fit & Controls (Before Coding)

- **Declare upfront:** arm category (`OPTIMUM | BASELINE | CANDIDATE`), `instrument_class` (`serving` vs `bench` — cross-class comparison refused), exact served vs delta artifacts (artifact identical across delta arms), and stop/futility rule (`docs/guides/agent-workflows/measurement-sufficiency.md`; formal gates are futility-only at interim looks).
- **Linear verify-cost fit (`SD-05`):** Fit `a + b*rows` (+ `c*rows*miss` for MoE) before tuning draft depth `K` or `--spec-draft-p-min`. Optimal `p_min` scales with `b/a` (`SD-03`: e.g. dense 27B / strong-skew Q38FN amortize wider windows; weak-skew MoE peaks at short `K`).
- **Draft-vocab, FT & CPU verify priors:** Audit code/symbol/non-EN coverage before trimming draft sub-heads (`SD-04`). Apply the `SD-06` 3-model negative prior against same-horizon quant-mismatch FT (distinct from untrained horizon gaps like `block=8->16`). On Zen 5 MoE verify, check dot-product work splitting across threads (`MS-10`).
- **Two-sided fired-knob control (`BOUNDED-NULL-1`):** Confirm fast-path log witness and positive control in **both** arms; missing power or fired-knob witness = `untested`, not negative.

## 3. Replay, Shape & Equivalence Traps

- **No fixed-anchor offline `tau` scoring:** Fixed-stride scoring inflates accepted length (`3.03` vs live `2.50`) by missing hard post-rejection decode starts.
- **No forced-answer acceptance:** Forced-answer replay inflates acceptance (`0.89-0.90` vs free-gen `0.83-0.86`); use forced replay only for A/A timing spread (`~0.06%`).
- **No short-test, warm-cache, or repeat-prompt extrapolation:** Short runs (`+27% -> +2%`) and warm caches (`+21% -> +0.3%`) overstate real gains; repeating prompts against warm context-reading drafters (`ngram-mod`) creates self-copy artifacts — include a non-context control arm.
- **Floor unit & rolling windows (`FLOOR-UNIT-1`):** Calibrate gating floors at `n >= 24` with explicit `unit` (`arm | session | process`); report worst rolling window alongside aggregate.
- **3-level quality equivalence & verify shape:** Declare equivalence level (bit-exact / margin-class near-tie / distribution KLD) and verify/LM-head shape (`-ub`, `-b`, `K`, `np`) as first-class variables. Never blame tree/KV logic for shape-induced attention flips without matched-prefix linear replay; outside exact-identity regimes use fail-closed KLD + `docs/guides/agent-workflows/spec-identity-gate-protocol.md` (and check expert/slot permutations or cross-boundary fusions against KLD, `PL-23` / `MG-18`).
- **Deterministic tail replay first:** For scorer/extractor changes, rescore banked outputs before regenerating inference.

## 4. Excluded Zen 2 / GeForce Inversions (`intake-3106` — DO NOT APPLY)

Raw `alesha-pro/inference-optimization-playbook` targets Zen 2 (EPYC 7642, AVX2, NPS1, DDR4, PCIe 3.0) + RTX 3090 GeForce. All 6 items below are **inverted** on EPYC 9655 `E22` + MI210 `gfx90a` (`research/deep-dives/intake-nov30-mega-batch/specdec-hybrid-state-and-serving.md`):

| Playbook ID | Zen 2 / RTX 3090 Premise | Why Inverted on EPYC 9655 `E22` / MI210 `gfx90a` |
|---|---|---|
| `MS-03` PDEP workaround | Zen 2 PDEP runs in slow microcode | Zen 5 has 3-cycle hardware PDEP — do not rewrite around PDEP. |
| `MS-17` AVX2-only fallback | Zen 2 lacks AVX-512 | Zen 5 has native 512-bit AVX-512 VNNI/VBMI (`GGML_IQK=1`). |
| `MS-04` NPS1 near-CCX pinning | 1-socket NPS1 4ch DDR4 | `E22` is NPS4 12ch DDR5-5600; re-test local/quarter/half vs `--interleave=all`. |
| `MS-14` 24-thread CPU cap | 4-8ch DDR4 saturates at 24T | 12ch DDR5-5600 scales to 48T (`248.8 GB/s`) & 96T (`539.3 GB/s`); physical cores only (SMT hurts). |
| `PL-07` PCIe 3.0 router-prefetch | PCIe 3.0 H2D/D2H bottleneck | Host runs PCIe 4.0 x16 (`~22-25 GB/s` pinned DMA, ~2x BW). |
| `PF-07` `gpu-unlock` FP32 throttle | Consumer GeForce FP32-accum cap | MI210 `gfx90a` CDNA2 has full-rate MFMA FP32 + 64 GB HBM2e (`1.64 TB/s` peak, ROCm 6.2). |

## 5. Verification & Verdict Provenance

- Run `python3 scripts/checks/agent_hygiene_lint.py scripts/` (`HYG001`-`HYG005`, `docs/reference/agent-config/INCIDENT_LOG.md`) and `python3 scripts/lint/check_pipefail_early_exit.py --strict <changed.sh>`.
- Record commit SHA + artifact path + protocol ID directly on verdicts (Vidya belief tags quarantined per 2026-11-29 Reset Directive).
