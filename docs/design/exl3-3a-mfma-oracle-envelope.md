# EXL3-3a: Offline Oracle Envelope Analysis & GEMV/MFMA Proposition Split

**Status**: Offline analysis, proposition splitter, and host verification COMPLETE (`2026-12-01`). Live MI210 rerun awaits next authorized GPU window (`EXL3-3a` G3/G4 closure).
**Task**: `handoffs/active/quantization-and-low-bit.md` (`EXL3-3a`, `[non-inference]`)
**Implementation**:
- [oracle_envelope.py](file:///workspace/repos/epyc-inference-research/scripts/kernel_rnd/exl3_gfx90a/oracle_envelope.py)
- [claimed_run.py](file:///workspace/repos/epyc-inference-research/scripts/kernel_rnd/exl3_gfx90a/claimed_run.py)
- [test_exl3_3a_oracle_envelope.py](file:///workspace/repos/epyc-inference-research/tests/test_exl3_3a_oracle_envelope.py)

---

## 1. Attribution & Problem Statement

In the 2026-10-03 MI210 run (`exl3-3-real-{mul1-k3,mul1-k4,mcg-k4}-20261003T151909Z`), `test_runtime.hip` executed two compute modes sequentially under `OperatorMode::materialized_weight_fp32_fma_v1` on the three pinned real fixtures (`T=3, K_dim=128, O=128`):

1. `Compute::wave64_gemv` (`gemv<NHW>` in `kernels.hip`) ran first and **passed** bit-exact (`0.0` error vs canonical FP32 golden) on all 384 elements of all three fixtures, writing `operator-output.gemv.f32`.
2. `Compute::mfma_prefill` (`mfma_tiled<WIN>` in `kernels.hip`) ran second and **failed** the output-relative tolerance `abs=1e-5, rel=1e-4 * |y|`:
   - `real-mul1-k3` index `9`: actual `-0.0198101` vs expected `-0.0198266` (`|Δ| = 1.64807e-5 > 1.19827e-5`)
   - `real-mul1-k4` index `10`: actual `-0.00217858` vs expected `-0.00216186` (`|Δ| = 1.67154e-5 > 1.02162e-5`)
   - `real-mcg-k4` index `8`: actual `0.076089` vs expected `0.076071` (`|Δ| = 1.80006e-5 > 1.76071e-5`)

Because `claimed_run.py` sealed a single combined `epyc.exl3.verifier.v1` row (`path='standalone_operators'`) from process exit code (`rc=1`), the passing `wave64_gemv` propositions were masked by the MFMA tolerance failure.

---

## 2. Root-Cause Proof: Wave64 GEMV vs `gfx90a` MFMA

### 2.1 Why `wave64_gemv` Matches Canonical FP32 Bit-for-Bit

In `kernels.hip`, `gemv<NHW>` assigns one output column `c` per wave64 lane and evaluates:
```cpp
for (unsigned i = 0; i < inputs; ++i) {
    sum = fmaf(w, act[i], sum);
}
```
in ascending `i = 0 .. 127` order in pure IEEE binary32 (`fmaf`), with no FP16 operand cast, no subnormal flush-to-zero, and no cross-lane reduction reordering. This is identical to `scripts/kernel_rnd/exl3/oracle.py::gemm`. Consequently, `wave64_gemv` exhibits **0.0** error against the canonical golden across all 384 elements of all three real fixtures (verified on the archived 2026-10-03 `operator-output.gemv.f32` binaries).

### 2.2 Why `mfma_prefill` Diverges by `1.65e-5 .. 4.42e-5`

`mfma_tiled<WIN>` executes `__builtin_amdgcn_mfma_f32_16x16x16f16`, whose hardware semantics differ from `gemv` in two ways:

1. **Binary16 operand quantization (`u_fp16 = 2^-11 ≈ 4.8828e-4`)**: Both `A` (activations) and `B` (weights) are cast to `_Float16` before the 16×16×16 matrix core multiply, while the accumulator is FP32 (`u_fp32 = 2^-24 ≈ 5.9605e-8`).
2. **CDNA2 (`gfx90a`) hardware FP16 subnormal Flush-To-Zero (FTZ, `0 < |v| < 2^-14 ≈ 6.1035e-5`)**: On `gfx90a`, `v_mfma_f32_16x16x16f16` flushes binary16 subnormal input lanes to `0.0` before the dot product.

On the three real fixtures in `materialized_weight_fp32_fma_v1`:
- Activations `X` are exact multiples of `1/16` in `[-0.5, 0.5]`, so `fl16(X) == X` with **0** subnormals.
- Materialized weights `W` are already binary16-rounded by `reconstruct()`, so `fl16(W) == W` — **except** real EXL3 input scales have small magnitudes (`|suh| ~ 0.0078..0.0224`), producing **58** (`mul1-k3`), **55** (`mul1-k4`), and **41** (`mcg-k4`) nonzero binary16 subnormals (`0 < |W| < 2^-14`) out of 16,384 weights.
- Note that commit `c5ba2dbbc` added power-of-2 per-row activation scaling `scale_a[mt]` in `mfma_tiled<WIN>` (eliminating FTZ on `a` in `fused_activation_transform`), while `bv` (`W`) remains unscaled in `materialized_weight_fp32_fma_v1`.

Evaluating the pure-Python FP16-input host models on the three real fixtures confirms the exact hardware behavior:

| Fixture | Fail Idx | Golden `G` | `dot_fp32(fp16(W), fp16(x))` (no FTZ) | `dot_fp32(ftz16(W), ftz16(x))` (with FTZ) | Recorded 2026-10-03 Actual | `|Actual - FTZ|` | `max_384 |Nov30 MFMA - FTZ|` |
|---|---|---|---|---|---|---|---|
| `real-mul1-k3` | 9 | `-0.01982659` | `-0.01982659` | `-0.01981011` | `-0.0198101` | `< 1.1e-8` (0.0 at f32) | `1.490e-8` |
| `real-mul1-k4` | 10 | `-0.00216186` | `-0.00216186` | `-0.00217858` | `-0.00217858` | `< 5.0e-9` (0.0 at f32) | `3.725e-9` |
| `real-mcg-k4` | 8 | `0.07607104` | `0.07607104` | `0.07608904` | `0.076089` | `< 4.0e-8` (0.0 at f32) | `7.451e-9` |

Thus `dot_fp32(ftz16(W), ftz16(x))` reproduces the MI210 MFMA outputs to **`<= 1.49e-8` (`< 1e-6`, ≤ 0.25 FP32 ULP)** across all 384 elements of all three real fixtures.

### 2.3 Why `abs=1e-5, rel=1e-4 * |y|` Was Mathematically Ill-Posed

An EXL3 trellis dot product of length `K_dim = 128` exhibits heavy sign cancellation: `|y|` can drop to `2.16e-3` (index 10 of `mul1-k4`) while the summand magnitude `S_mag = sum_{i=0}^{K-1} |w_i x_i|` is `0.308` (~143x larger). Neither FP16 input rounding (`u_fp16 * |w_i x_i|`) nor subnormal FTZ (`|w_i x_i|` for `|w_i| < 2^-14`) scales with the cancelled sum `|y|`; both scale with the input/summand norms.

---

## 3. Dimension-Aware MFMA Error Bound & Falsifiability

For dot product dimension $K_{\text{dim}}$ (`inputs`, here `128`), IEEE binary16 input roundoff $u_{16} = 2^{-11}$, IEEE binary32 accumulation roundoff $u_{32} = 2^{-24}$, and subnormal FTZ threshold $\tau_{16} = 2^{-14}$:

Let $w'_i = \text{ftz}_{16}(w_i)$ and $x'_i = \text{ftz}_{16}(x_i)$. Every summand satisfies:
$$|w'_i x'_i - w_i x_i| \le \begin{cases} |w_i x_i| & \text{if } 0 < |\text{fl}_{16}(w_i)| < \tau_{16} \text{ or } 0 < |\text{fl}_{16}(x_i)| < \tau_{16}, \\ (c_{\text{in}}\, u_{16} + u_{16}^2)\, |w_i x_i| & \text{otherwise}, \end{cases}$$
where $c_{\text{in}} \in \{0, 1, 2\}$ counts operands undergoing non-exact FP32→FP16 rounding ($c_{\text{in}}=1$ for `materialized_weight_fp32_fma_v1` matching `Exl3GemmParity`; $c_{\text{in}}=2$ when both operands originate in FP32). Including worst-case $K_{\text{dim}}$-term FP32 accumulation ($\le K_{\text{dim}}\, u_{32}\, S_{\text{mag}}$ to first order), the **declared MFMA analytical bound** is:

$$\text{Bound}(t, c) = \left(c_{\text{in}}\, u_{16} + K_{\text{dim}}\, u_{32}\right) S_{\text{mag}}(t, c) + \text{FTZ}_{\text{bound}}(t, c)$$

where:
- $S_{\text{mag}}(t, c) = \sum_{i=0}^{K_{\text{dim}}-1} |w_{i,c}\, x_{t,i}|$,
- $\text{FTZ}_{\text{bound}}(t, c) = \sum_{i \in \mathcal{S}(t,c)} |w_{i,c}\, x_{t,i}| \le 2^{-14}\left(\|x_t\|_1 + \|w_c\|_1\right)$ over subnormal-input indices $\mathcal{S}(t,c)$.

We pair this analytical bound with:
1. **`Exl3GemmParity` RMS guard**: $\text{rms}_{\text{kern}} \le 3.0 \times \text{rms}_{\text{comp}}$ (rejects systematic drift).
2. **FP16-FTZ host oracle cross-check**: $|\hat{y}_{t,c} - \text{dot}_{\text{fp32}}(\text{ftz}_{16}(W), \text{ftz}_{16}(x))_{t,c}| \le 10^{-6} + K_{\text{dim}}\, u_{32}\, S_{\text{mag}}(t, c)$.

### 3.1 Note on $L_2$ Norm Forms (`u_fp16 * ||w||_2 * ||x||_2` vs `sqrt(K) * u_fp16 * ||w||_2 * ||x||_2`)

By Cauchy-Schwarz, $S_{\text{mag}} \le \|w\|_2 \|x\|_2 = K_{\text{dim}} \|w\|_{\text{rms}} \|x\|_{\text{rms}}$. Note that if the $K$-factor is written in RMS norms ($K_{\text{dim}} u_{16} \|w\|_{\text{rms}} \|x\|_{\text{rms}}$ worst-case, or $\sqrt{K_{\text{dim}}} u_{16} \|w\|_{\text{rms}} \|x\|_{\text{rms}}$ statistical), converting RMS to $L_2$ divides by $K_{\text{dim}}$. Multiplying $\sqrt{K_{\text{dim}}} \times u_{16} \times \|w\|_2 \|x\|_2$ directly over-relaxes the envelope by $\sqrt{128} \approx 11.31\times$ (`2.29e-3 .. 4.53e-3`), which would fail to reject a single-bit trellis flip on `real-mul1-k4` (`9.20e-4`). Using the summand-$L_1$ + FTZ bound keeps the analytical ceiling tight (`1.4e-4 .. 3.0e-4`) and rejects **all** planted defects fail-closed:

| Fixture | Observed `max \|Δ vs G\|` | `max \|Δ\| / Bound` | `max \|Δ vs FP16-FTZ\|` | Planted `trellis[0]^=0x40` `max \|Δ\|` | Planted Lane-Swap `col^1` `max \|Δ\|` |
|---|---|---|---|---|---|
| `real-mul1-k3` | `3.596e-5` | `0.1984` (PASS) | `1.490e-8` (PASS) | `1.949e-3` (FAIL) | `0.2383` (FAIL) |
| `real-mul1-k4` | `2.977e-5` | `0.1736` (PASS) | `3.725e-9` (PASS) | `9.197e-4` (FAIL) | `0.2532` (FAIL) |
| `real-mcg-k4` | `4.424e-5` | `0.1436` (PASS) | `7.451e-9` (PASS) | `3.182e-3` (FAIL) | `0.3119` (FAIL) |

---

## 4. Separate Sealed Propositions Contract

`oracle_envelope.py` and `claimed_run.py` enforce two independent `epyc.exl3.verifier.v1` propositions per fixture run (non-masking):

| Proposition ID | Path | Comparator | Envelope / Criterion |
|---|---|---|---|
| `gemv_exact_fp32_envelope` | `wave64_gemv_materialized_fp32` | `canonical_fp32_fma_oracle` | Unchanged strict canonical FP32 (`abs=1e-5, rel=1e-4`, or exact `0.0` with `--gemv-require-exact`). Sealed `pass` even if MFMA fails. |
| `mfma_fp16_input_envelope` | `mfma_prefill_fp16_input_fp32_acc` | `fp16_ftz_aware_k_scaled_oracle` | Analytical `(c_in*u_fp16 + K*u_fp32)*S_mag + FTZ_bound`, `rms_kern <= 3*rms_comp`, and FP16-FTZ oracle (`<= 1e-6 + K*u_fp32*S_mag`). |

---

## 5. Exact MI210 Rerun Commands (When GPU Window Opens)

1. Build source-bound ROCm 6.2 `gfx90a` binary (CPU-only, no GPU touch):
```bash
python3 /workspace/repos/epyc-inference-research/scripts/kernel_rnd/exl3_gfx90a/build.py \
  --output /mnt/raid0/llm/artifacts/exl3-3a-build
```
2. Under an authorized exclusive MI210 window (`--owner-run` or active delegated `--lease-id`), run all three real fixtures with `claimed_run.py` (which now automatically invokes `seal_split_propositions` to emit distinct `gemv_exact_fp32_envelope` and `mfma_fp16_input_envelope` verifier rows):
```bash
for fx in real-mul1-k3 real-mul1-k4 real-mcg-k4; do
  python3 /workspace/repos/epyc-inference-research/scripts/kernel_rnd/exl3_gfx90a/claimed_run.py \
    --root /workspace \
    --contract-root /workspace/repos/epyc-inference-research \
    --build /mnt/raid0/llm/artifacts/exl3-3a-build \
    --output /mnt/raid0/llm/artifacts/exl3-3a-${fx} \
    --owner-run --holder inference --task-id EXL3-3a \
    --fixture /workspace/repos/epyc-inference-research/scripts/kernel_rnd/exl3/fixtures/${fx}/manifest.json
done
```
