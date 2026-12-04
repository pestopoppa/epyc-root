# DS41-VERIFY P6 Live 48T CPU-Only Depth Sweep Complete + Chain #1 Running (2026-12-04)

- **Session:** `antigravity-cpu-v12` (S2 — Pure E22 CPU, Nodes 2+3 `48-95`, port `18412`, `HIP_VISIBLE_DEVICES=-1`).
- **P6 () CPU-only sweep receipt pushed:** `epyc-inference-research` commit `a3283f4b3` (`data/ds41-verify-20261204/p6_cpu_calib_receipt.json`).
- **Live 48T DS41F sweep (5 reps/config across `d1k` and `d32k`):**
  - `ctx=1024`: `nospec` ~11.95 t/s, `d0` ~11.76 t/s, `d1` ~11.72 t/s, `d2` ~12.38 t/s, `d3` ~12.38 t/s, `d4` ~12.39 t/s.
  - `ctx=32768`: `nospec` ~11.38 t/s, `d0` ~11.67 t/s, `d1` ~11.82 t/s, `d2` ~11.99 t/s, `d3` ~11.95 t/s, `d4` ~11.96 t/s.
- **Status:** P6 `[ ]` remains open pending Chain #7 (`>=512`-round uncensored `DS41-CONF.1` calibration, already PID-chained on Nodes 2+3) and S1 GPU-split arm.
- **Nodes 2+3 pipeline:** Chain #1 (`task-255`) auto-started at 0.0s idle gap; Chain #2 (`task-259`, P2/P5 unblocker) queued next, followed by 35 additional PID-chained 48T stages (through Super-165+ A/B & parity).
