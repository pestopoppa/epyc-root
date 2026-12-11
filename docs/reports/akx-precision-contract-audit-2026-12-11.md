# AKX precision, tolerance and coverage contract audit (offline), 2026-12-11

Task: `AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1`. No server, GPU, benchmark or loop launch; `op-ak-hold` untouched; no external code copied.

## Retained receipts audited

| Source | Finding |
|---|---|
| `data/champion/receipts/` (88: 68 cells, 20 gates) | No contract hash. No cell has a precision or residency field; 12 cell shapes do not mention KV in their text. 71 lack `evidence_sha256` (many of those name a commit-pinned git path instead). 17 name `/dev/shm` or `llm/tmp` evidence, and 16 of those files no longer exist. |
| Keep-gate v2, `epyc-inference-research` `b36512eaea1c:data/keepgate-k14-20261206/k14v2_mi210_full_receipt.json` | Has numeric class per op and per-case tolerance. The text contains no seed, residency, VRAM, input-mutation or aliasing record, and no frozen contract hash. |
| `ae227845a:data/wave37-20261208/noreg_vs_v11_wave37_0a183dfce.json` | Records argv (KV types included), ABBA spread and baseline build per cell. No byte or residency field seen in the top-level keys. |
| `fed98acb3:data/wave37-20261208/gpu_gate_w37_0a183dfce.json` | Records binary hashes and `rocm_smi` VRAM before and after, not per-arm residency. |
| `AKX-SOLSCORE-1.json` | `authority=descriptive_only`, `promotion_input=false`; 62 of 117 keeps are BOUND-AUDIT. Stays descriptive. |

Champion counts reproduce with `scripts/kernel/akx_contract_audit.py audit`. The research receipts were sampled (first cell, top-level keys, text search), not audited field by field. No retained `fast_p` figure was found in this repo's scripts, tests, data or reports, so no historical denominator was recomputed.

These are disclosure gaps. They do not show that any past verdict is wrong.

## Rules now enforced (`scripts/kernel/akx_contract_audit.py`)

- The contract (reference, numeric class, atol/rtol, precision, shapes, tasks, threshold p, input hashes) is hashed before selection; the pinned hash is passed from outside the receipt. Any change is rejected. INT-EXACT requires zero tolerance.
- At least 5 distinct seeded inputs, plus near-zero, cancellation, extreme, tail, NaN, Inf, subnormal, unaligned-length and zero-length cases. Fixture bytes are hash-checked.
- Planted mutants (precision, output, zeros, constant, input mutation, stream state, buffer alias) must all be killed; inputs are run forward and reversed.
- Baseline and candidate each disclose precision (equal to the contract), byte width (equal to each other) and VRAM/RAM bytes. Residency differences and an uncovered device (gfx90a or Zen 5) are flagged, not rejected.
- Attempted and failed variant counts are required. `fast_p = pass_count / total_tasks` over the frozen task list, where a pass is correct and strictly faster than p. Failed tasks carry no speedup; speedup must equal `baseline_ms / candidate_ms`, so 1.0 floors are rejected.
- BOUND-AUDIT and AKX-SOLSCORE are allowed only in a `descriptive` block and never change the verdict.

## Limits

- Enforcement in `champion.py receipt` is opt-in (`--akx-contract --akx-contract-sha256 --akx-receipt`). Existing receipts and promotion flow are unchanged; making it mandatory is an operator/owner decision.
- The canaries are host-side, backend-agnostic fp32 fixtures on flat buffers, tested against a Python reference only. No CPU or HIP kernel is wired in; each needs an adapter, and gfx90a runs need the usual grant.
- The validator checks what a receipt states. It does not prove the stated residency or timings were measured.
- Comparison treats `-0.0` and `+0.0` as equal.
