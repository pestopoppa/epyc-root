# Exact C22 FFN-down operator diagnostic under gfx90a input FTZ

The original readiness is an immutable IEEE stress failure. Its actual QKV symbol, compiled image, custody and typed failed verdict remain in the predecessor packet. There was no solution search. The successor tests a different, narrower numerical question: the same C22 default and same-flag candidates against the documented gfx90a binary16 input behavior. AMD describes FP16 MFMA subnormal input/output flush on MI200. This test's C/D and accumulate contract is F32. The reference applies only binary16 operand flush before independent double accumulation. [AMD rocBLAS MI200 design notes](https://rocm.docs.amd.com/projects/rocBLAS/en/latest/conceptual/rocblas-design-notes.html#instinct-mi200-gfx90a-considerations)

The independent CPU prediction uses the exact QKV seed, K=5120 and all 64 original stress coordinates. It reproduces the predecessor's three IEEE discrepancies to the precision printed in the native log.

| Stress group | Original native rel L2 / max abs over RMS against IEEE | Host FP16-input-FTZ prediction against IEEE | FTZ reference nonzero cells |
|---|---|---|---:|
| Subnormal A | 1 / 1.62181 | 1 / 1.6218123 | 0 of 8 |
| Subnormal B | 1.01639 / 2.3416 | 1.0163877 / 2.3416022 | 7 of 8 |
| Both subnormal | 1 / 1.60524 | 1 / 1.6052362 | 0 of 8 |
| Cancellation | 0 / 0 | 0 / 0 | 8 of 8 |
| General | 4.76857e-7 / 1.61666e-6 | 0 / 0 | 32 of 32 |

The B stratum contains the minimum normal binary16 value at the seeded endpoints. The bit rule preserves normals, including that boundary, and signed zeros. Subnormal operands map to signed zero. The arrays uploaded to GPU remain unchanged. The original IEEE oracle remains in logs as `stress_ieee_diagnostic`, with FAIL status retained where it fails. It does not govern the separately scoped FTZ diagnostic.

The existing full-pair C9 relative L2 ≤3e-5 and max abs / incumbent RMS ≤3e-4 checks apply unchanged. Each FTZ nonzero-reference stratum independently uses the same two limits and its own RMS. Every zero FTZ reference coordinate must have numerical zero in each arm and bitwise equality between incumbent and comparison. This includes the single zero in the mixed B stratum. No epsilon is used on zero. Incumbent FTZ failure stops before enumeration. The diagnostic retains wrapper/direct and A/A default byte parity, exact ABI/flags/library, all five original stress groups and the incumbent override. No alternative rocBLAS implementation, BF16 change, model release gate, or served speed conclusion follows.

The successor strict host build and fenced checks cover positive/negative binary16 zeros, smallest/largest subnormals, minimum normal, ordinary normals, retained IEEE diagnostic failures and FTZ-specific incorrect-zero and incorrect-nonzero examples. Actual device stress, dispatch, workspace, and timings remain unverified. Raw predecessor hashes are in `PREDECESSOR.sha256`, evaluated from the predecessor directory. No predecessor file was changed.

Source seal `5ba9aa952626cce36b5c0b5490250ef170f83ef7c2b49839ff2988bf4d37757a`; client `42e8bae9808827cb299d083cd55f0fec084017ec2e490194638a2533ee51af51`. Owner reviewed the source-only successor. No native FTZ successor or timing has run.

Next: kernel owner runs separately authorized publisher readiness, then the bounded standard-keeper body only if its checks pass.
