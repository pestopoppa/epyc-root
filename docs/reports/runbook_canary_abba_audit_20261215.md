# Runbook canary and ABBA audit — 2026-12-15

Scope: Runbook v1.1 §3.4, §4–5 and `scripts/autokernel` offline screens, compared with the six requested cuda-xray gate concepts. This is a coverage audit, not a GPU execution or an assertion that the new helpers are wired into a launcher.

| Gate | Existing | Gap | Added guard |
|---|---|---|---|
| Output guard canaries | `run_p8_canaries.py` runs boundary and injected-fault checks for eight named operations. G3 requires correctness and boundary sweeps. | No universal pre/post output guard for all kernels established. | `guarded_buffer` and `validate_canaries` wrap and check both byte guards. |
| Interior poison | G3 specifies NaN/0xa5 output poison; Tier A requires poisoning and a tamper check. | Not demonstrated as universal, nor a standalone unwritten-element validator. | `validate_poison` detects elements still entirely sentinel-valued. |
| Odd tails / primes | G3 covers bm−1, bm, bm+1 and 2bm−1 boundaries; P8 has a fixed operation matrix. | No general wave64 and prime multidimensional differential matrix established. | `odd_tail_shapes` supplies M/N/K tails and prime combinations; caller must run and compare against an oracle. |
| Multi-candidate ABBA | §5.1 requires minimal ABBA; §4 pre-registers sampling and futility. | No familywise Holm correction established. | `holm_abba` computes paired ABBA block effects, normal CIs and Holm step-down decisions. |
| MI210 L2 flush | No explicit 8 MiB capacity or flush threshold found in the runbook or inspected preflights. | No cold-flush size guard established. | `validate_l2_flush` requires strictly more than 8 MiB; 16 MiB is recommended. Size alone cannot attest access or eviction. |
| gfx90a VGPR/LDS | G2 reviews occupancy and VGPR reserve; occupancy-only drops are advisory. `reciprocal_source_preflight.py` screens wave64 source hazards; `fpa_gfx90a.py` has a separate 512-VGPR-per-lane model and LDS bound. | No explicit requested 256-VGPR cliff and 64 KiB LDS comparison gate established. | `occupancy` and `occupancy_gate` compare resource bounds with four-register rounding; advisory, not a runbook hard rejection. |

The 256-register model has steps at allocated 64, 84 and 128; 168 and 256 are review points within its one-wave region, not additional mathematical occupancy cliffs. It is an intentionally simplified bound, not a measured hardware occupancy calculator: allocation granularity, SIMD placement, workgroup geometry, other limits and actual compiler resource metadata require independent verification. The existing FPA's 512-register assumption differs; these models should not be conflated without hardware validation.

The poison check can reject legitimate output equal to the sentinel, and cannot detect unwritten elements whose bytes happen to change; use independent sentinels and an oracle. Canary checks detect guard changes, not writes outside the observed allocation. The ABBA normal approximation assumes independent blocks and adequate sample size; two-sided CIs are rank-specific, Holm decisions require all earlier rejections, and neither optional stopping nor selection outside the declared family is corrected. The helper does not establish a performance win without a prespecified direction and valid measurement protocol.

All helpers are offline and opt-in; callers must apply them to real device buffers and timing receipts. No retired AutoKernel loop scripts or hold configuration were changed, and the `op-ak-hold` remains intact.
