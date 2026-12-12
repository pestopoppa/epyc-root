# AKX primitive catalogue (operator guide)

Task: AKX-PRIMITIVE-CATALOG-CONTRACTS-1. Data: `akx-primitive-catalog.yaml`. Tooling: `scripts/autokernel/primitive_contracts.py`. Tests: `tests/test_akx_primitive_contracts.py`. Everything is offline; no GPU run and no AutoKernel loop is authorised by this (op-ak-hold intact).

## Entry schema
Each primitive carries provenance (repo, path, commit, symbols, verified_by) and our per-silicon fields (`inputs`, `legal_shapes`, `isa`, `ftz_rounding`, `sync_contract`). The paper's schema is silicon-agnostic, so these are our additions. The `contract` is the Kernel Contracts 8-part record (intake-3971):

| field | meaning |
|---|---|
| id | `C-{PRC,ORD,CMP,EXC}-NN` (precision, ordering, composition, exception) |
| scope | where the contract applies |
| pre / post | precondition / postcondition |
| tolerance | `{kind: absolute\|relative\|ulp\|elementwise\|bit_exact, value, epsilon_basis}`; the basis must come from precision class, never from the implementation's own measured error |
| oracle | `{kind: higher_precision\|alternate_stack\|algebraic_property, ref}` |
| measurement_protocol | how it is checked (operator runs GPU parts) |
| violation_signature | what a breach looks like |

## Inventory (llama.cpp @ fdfabc802; probe header in this repo)
- gfx90a: `exl3.cu` mfma_tiled (C-PRC-01) and gemv (C-ORD-01); `fattn-gqa-verify.cu` (C-CMP-01); `wave64_s_memrealtime_probe.hpp` (C-EXC-01).
- Zen 5 AVX-512: `arch/x86/quants.c` vec_dot_q4_0_q8_0 (C-PRC-02) and quantize_row_q8_0 (C-ORD-02); `arch/x86/repack.cpp` gemv_q4_K_8x8_q8_K (C-PRC-03) and gemv_q8_0_4x8 avx512vnni (C-PRC-04).

Entry details such as `legal_shapes`, `isa` and waitcnt/sync notes were read from source and tests. They are not hardware-measured here.

## Validator (fail closed)
`python scripts/autokernel/primitive_contracts.py validate docs/guides/akx-primitive-catalog.yaml [--check-paths]`
Rejects missing or unknown contract fields, bad ids, invalid tolerance or oracle, non-hex commits, duplicate ids, and a sources list citing the no-audited anchor.

## Traces
`trace FILE.jsonl` parses event-tagged JSONL (`run_start`, `sweep_start`, `measurement`, `calibration`, `run_end`). Untagged legacy lines are rejected and truncated traces fail. The format follows ashiba-verify (intake-3976, Apache-2.0). This is a clean original implementation and no code was copied. Freivalds measurement events must record seed, k, atol, rtol and max_residual.

## Three-state calibration
`calibrate` runs stub (zeros), bad (passes smoke checks, one corrupted element) and good (correct) against the validator. A contract whose protocol cannot separate them is mis-specified.

## Freivalds (k=10, optional)
Randomized `A(BR)` vs `CR` check with configurable atol/rtol, a cheap probabilistic complement for large GEMMs. It runs ALONGSIDE the strict bit-exact or tolerance gate and can only tighten a verdict. It never replaces the strict gate or rescues a strict failure. It costs too much on small skinny GEMMs (intake-3976 overhead data is MI300X, not MI210).
