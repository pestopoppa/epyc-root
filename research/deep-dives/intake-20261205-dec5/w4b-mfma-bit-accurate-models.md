# W4-B deep dive: bit-accurate MFMA models (MMA-Sim, arXiv 2511.10909v3) and the MIOpen MI200 FTZ note

- **Date:** 2026-12-05. **Wave:** wave4, shard `wave4b`. **Lane head:** `d6f22d341b7830db458b517f1aaf3f8b1913129d`.
- **JSON:** `/mnt/raid0/llm/tmp/dive-dec05-2026/wave4_shards/wave4b.json`. It holds 2 entries and 20 anchors. Every anchor passed `check_quote.check` (found and numeric_ok); the builder fails closed.
- **Scratch:** `/mnt/raid0/llm/tmp/dive-w4b/`
  - `build_w4b.py` (anchor check and assembly) and `fix1.py` (anchor repair)
  - `entries.json`, `operator_checks.json`
  - `find_q.py`, `mag.py` (quote locator and magnitude inspector)
  - No figures were produced.
- **Context read first:** `w3a-hip-launch-bitwise-equivalence.md` (D5-W3A-03 canary with an fp16-normal `r`).
- **In-house code:** read with `git show` at llama.cpp v11 `32a68f07a`, read-only.

## Answer to the operator

**(1) What gfx90a MFMA actually computes** (3570 Table III and Algorithms 1, 2 and 4; hardware tested was an MI250X, the same gfx90a ISA):

| CDNA2 instruction class | Model | Internal arithmetic | Order inside one MFMA | Subnormals |
|---|---|---|---|---|
| `v_mfma_f32_*f16` | Φ_FTZ-MulAdd, L_max 4 | Every mul and add is an FP32 RNE op (FTZ-Mul, FTZ-Add). No wide or fused accumulator. | Products are summed pairwise in groups of 4, giving `(p0+p1)+(p2+p3)`. The group sums are then added to C one after another. | A, B and the FP32 C input are flushed to +0. Any FP32 product or sum below 2^-126 is flushed with its sign kept. |
| `v_mfma_f32_*bf16` (no `_1k`) | Φ_FTZ-MulAdd, L_max 2 | Same as f16 | Pairs, then a chain into C | Same as f16 |
| `v_mfma_f32_*bf16_1k` | Φ_FTZ-MulAdd, L_max 4 | Same as f16 | Groups of 4, like f16 | Same as f16 |
| `v_mfma_f32_*f32`, `f64` | Φ_FMA | One RNE FMA per k | A sequential FMA chain | No FTZ is stated for this model |
| `v_mfma_i32_*i8` | **not modelled** (floating point only) | Integer: exact (inference) | Irrelevant | n/a |

**The 3559/W3-A working assumption is overturned for gfx90a.** That assumption was "one rounding over the instruction_k exact products". On gfx90a there is one rounding per add. One exact rounding (E-FDPA) happens only on CDNA1. CDNA3 uses truncated F=24 with internal round-down.

**The bf16 and bf16_1k instructions give different bits for the same input.** In the paper's example, bf16 gives −0.375 and bf16_1k gives 0.0. v11 uses both: `mma.cuh:1286` (`_1k`) and `:1293` (`16x16x8bf16`).

**(a) Keep gates.** The three classes in the table call for three different gates (D5-W4B-01):

- **INT-EXACT** legs: bit-exact against the CPU scalar reference is sound. These are the i8 MFMA core of MMQ and the dequant `to_float`/`GET_ROWS` legs of `AKX-ALL-31.QDEC` (`autokernel-akx-program.md:L424 @ d6f22d3`).
- **FMA-CHAIN** legs (f32/f64 MFMA and VALU fma): bit-exact against CPU only when the CPU reference uses the same k order and the same split/wave order.
- **FTZ-MULADD** legs (f16/bf16 MFMA): use two checks.
  - Bit-exact against a **pinned GPU config**: same instruction, tile, split and wave order. The L49 race canary (`autokernel-akx-program.md:L49 @ d6f22d3`, HIP arm PASS 2026-12-04) already does this for the same config.
  - Against CPU, an **FTZ-aware envelope**. The in-house precedent is `fp16_ftz_aware_k_scaled_oracle` (`quantization-and-low-bit.md:L67`).
- **The W3-A canary needs one more constraint.** fp16-normal `r` is necessary but not sufficient. Every product a·b and the C value must also stay at or above 2^-126, because of FTZ-Mul and the flush on C.
- **The canary sees two levels of order.** Inside one instruction the order is pairwise-in-4; across instructions it is the kernel's own order.

**(b) Can a CPU reference ever be bit-identical to gfx90a MFMA?**

- **Yes, if the reference is instruction-accurate.**
  - Every CDNA2 floating-point MFMA is a composition of FP32 or FP64 IEEE RNE operations in a documented tree, plus FTZ.
  - MMA-Sim runs CPU-only ("Software-only experiments with MMA-Sim can run on CPUs without a GPU").
  - *Inference:* fp16×fp16 and bf16×bf16 products are exact in FP32, so an FMA on Zen 5 gives the same bits as mul-then-add, except at the FTZ threshold.
- **No, for the ggml CPU backend as it stands.** Three things differ:
  1. The tree is different.
  2. There is no flush. An fp16 subnormal converts to a *normal* fp32 under `vcvtph2ps`, so MXCSR DAZ/FTZ cannot reproduce it (inference).
  3. The split-K, wave and DPP order is different.
- **Conclusion:**
  - "Bit-exact vs CPU" is meaningful for INT-EXACT legs.
  - It is meaningful for FMA-CHAIN legs only when the order matches.
  - For FTZ-MULADD legs it is meaningful **only** against an emulator such as MMA-Sim combined with the kernel's exact order.
  - Everywhere else, use "bit-exact vs a fixed GPU config" plus an FTZ-aware envelope against CPU.

**New in-house finding (from reading the code, not measured).** The default v11 HIP verify-attention path has a one-sided FTZ bias. The path is `fattn-gqa-verify`, with `GGML_HIP_VATTN_RF=7` on by default and `RF7_PREC=0` (`:3192`, `:3296`).

- The softmax weight `p = exp(s − m)` is summed into `l` in f32 (`:250-251`).
- The same `p` is stored as `_Float16` (`:252`) for `v_mfma_f32_16x16x16f16` P·V (`:305`).
- Every `p < 2^-14 ≈ 6.1e-5` is therefore dropped from the numerator and kept in the denominator, so |O| shrinks.
- This is bias, not noise. Random-input op tests rarely reach it, because short `n_kv` with random logits seldom gives `p < 6e-5` mass.
- A fix knob already exists: `GGML_HIP_VATTN_RF7_PREC` routes through f32 MFMA (`:1548-1550`).
- D5-W4B-02 settles whether it matters, starting with a CPU-only gate.

## Per-entry findings

### intake-3570: MMA-Sim / CLFP (Xie, Xu, Wang, Yang, Yang; Microsoft Research)

- **Verdict:** adopt_patterns. Novelty high, relevance high, credibility 4. **Read depth:** FULL (v3, 100,622 characters).
- **Credibility breakdown:**
  - Recency +1.
  - Microsoft Research +1.
  - Vendor corroboration from 3571 +1.
  - In-house bit-for-bit FTZ replication +1 (`EXL3-MFMA-FP16-ENV-1`, `quantization-and-low-bit.md:L280`).
  - No peer-review credit: the venue is unconfirmed. Only the AE repo name `MMA-Sim-MICRO2026-AE` hints at MICRO 2026.
- **Method (CLFP), five steps:**
  1. Check that the instruction is deterministic and gives the same result at every output position.
  2. Recover the summation tree with an FPRev-style U/−U/v swamp probe. FPRev was extended to handle high-precision fused sums.
  3. Run feature-probing tests: precision (Add(U, ε) halving), rounding mode (U+0.5ε, U+1.5ε and the tie variants) and product renormalization.
  4. Run randomized differential testing. Random bit-streams were the most useful input type.
  5. Reduce each mismatch to its minimum failing subset and turn it into a new probe.
- **Cost:** 2–12 h per instruction. CDNA3 FP8 needed ten revisions.
- **Discrepancy table (same input):**
  - CDNA1 −0.875 (exact).
  - CDNA2 −0.375 (bf16) or 0.0 (f16, bf16_1k).
  - CDNA3 −0.5, or −1.0 for FP8.
  - FP32 and FP64: −0.875 everywhere.
- **Precision bottlenecks:**
  - CDNA2 FP16 input FTZ: error up to 2^-14.
  - NVIDIA FP8: F=13 with RZ to E8M13.
  - NVIDIA FP16 output.
  - CDNA3 internal round-down, which is asymmetric and gives a negative bias.
- **Workarounds:**
  - Scale the inputs: CDNA2 MSE goes from 7.632e-9 to 1.591e-18. This beats PyTorch's fp16→bf16 cast.
  - Use the MMA with C = 0 and accumulate in FP32 on the vector units (for CDNA3).
- **Code:** MIT, at `github.com/microsoft/MMA-Sim`, installable with `pip install mmasim mmasim-kernels`. Not read this session.

### intake-3571: MIOpen 3.6.2 "MI200 MFMA behavior specifics"

- **Verdict:** already_integrated. Novelty low, relevance medium, credibility 3. **Read depth:** FULL (2,581 characters).
- **What it says:**
  - On MI200, `MFMA_F16`, `MFMA_BF16` and `MFMA_BF16_1K` flush subnormal inputs and outputs to zero. `MFMA_F32` is not named.
  - The **alternate implementation** converts fp16 into bf16 range with conversion instructions, at reduced accuracy.
  - It covers **convolution only**. It is off by default for forward, and on by default for backward-data and backward-weights.
  - It is selected per descriptor with `miopenSetConvolutionAttribute(..., MIOPEN_CONVOLUTION_ATTRIB_FP16_ALT_IMPL, nonzero)`.
  - Or it is selected for every direction with the env var `MIOPEN_DEBUG_CONVOLUTION_ATTRIB_FP16_ALT_IMPL=1/0`.
- **Nothing for us to use:** the page says nothing about GEMM, rocBLAS or hipBLAS, and ggml HIP never calls MIOpen.
- **Already integrated:** EXL3-MFMA-FP16-ENV-1 already proved gfx90a FP16 FTZ bit-for-bit.

## Performance principle × hardware

| Principle (source) | MI210 gfx90a | EPYC 9655 Zen 5 | Cost / value |
|---|---|---|---|
| f16/bf16 MFMA = FP32-RNE pairwise tree + FTZ (3570) | Applies directly (same ISA; validated on MI250X). Bits depend on the instruction choice (bf16 vs `_1k`) and on the kernel order | CPU is only the reference side. Exact emulation needs software FTZ and the tree | Knowledge / high |
| f32/f64 MFMA = sequential RNE FMA chain (3570) | The PREC knobs (`VATTN_RF7_PREC`, `gated_delta_net` f32 MFMA) avoid FTZ entirely | A same-order AVX-512 FMA loop can match bit-for-bit (inference) | Small / medium |
| Scale inputs above 2^-14 instead of casting to bf16 (3570 vs 3571) | Fix lever for f16 P/V in FA and for f16 dequant MFMA routes | N/A | Small / medium |
| Instruction-accurate CPU oracle (MMA-Sim, MIT) | Validate on MI210 with the CDNA2 equivalence test (about 1 h of GPU) | Runs on Zen 5 as Python | Small / high |
| U/−U/v swamp and rounding probes (3570 CLFP) | Same as D5-W3A-03. Keep fp16 values and FP32 products/C normal | Portable | Small / high |
| MIOpen ALT_IMPL flags (3571) | Convolution-only and inapplicable to ggml HIP | N/A | None |

## Operator-claim checks

| Claim | Status | Evidence |
|---|---|---|
| MI200 fp16/bf16 MFMA flushes subnormal inputs (W3-A) | CONFIRMED (extended) | 3571 para 1. 3570 §IV-A1 adds that C and FP32 intermediates below 2^-126 are flushed too |
| An fp16-normal `r` makes the W3-A canary valid on gfx90a | PARTIAL | Products and C must also be ≥2^-126. The method equals 3570 Step 2 |
| 3570 models CDNA1/2/3 (gfx908/90a/942) | CONFIRMED | §III-B, §III-C |
| 3570 models i8 MFMA | NOT-FOUND-IN-SOURCE | Floating point only |
| Validated on MI210 | NOT-FOUND-IN-SOURCE | MI250X; D5-W4B-04 closes this |
| gfx90a f16/bf16 MFMA uses one wide rounding per instruction | OVERTURNED | Φ_FTZ-MulAdd: one RNE per add |
| MIOpen alt impl: ops, flags, env | CONFIRMED | Convolution only; attribute plus `MIOPEN_DEBUG_…_FP16_ALT_IMPL` |
| A CPU reference can be bit-identical to gfx90a MFMA | PARTIAL | Yes with an instruction-accurate emulator and matched order; no for the ggml CPU backend |

## Per-claim verdicts

| Entry | # | Claim (short) | Status |
|---|---|---|---|
| 3570 | 0 | 10 architectures incl. gfx908/90a/942 on MI100/MI250X/MI300X | CONFIRMED (not MI210) |
| 3570 | 1 | CDNA2 f16/bf16 = FP32-RNE FTZ-Add/Mul; inputs flushed to +0; intermediates flushed with sign kept | CONFIRMED |
| 3570 | 2 | pairwise groups L=2/4/4, then chain; bf16 −0.375 vs f16/bf16_1k 0.0 | CONFIRMED |
| 3570 | 3 | f32/f64 MFMA = RNE FMA chain; the only cross-vendor-consistent class | CONFIRMED |
| 3570 | 4 | MIT, PyPI, CPU-only mode | CONFIRMED (repo not read) |
| 3570 | 5 | about 1M tests per instruction; FTZ ≤2^-14; MSE 7.632e-9→1.591e-18 | CONFIRMED |
| 3571 | 0 | MFMA_F16/BF16/BF16_1K flush subnormals | CONFIRMED (narrowed: f32 not listed) |
| 3571 | 1 | alt impl via bf16 exponent range, reduced accuracy | CONFIRMED |
| 3571 | 2 | forward off, backward-data/weights on | CONFIRMED |
| 3571 | 3 | attribute and env var (1 = on, 0 = off), all directions | CONFIRMED (convolution only) |

## Derived actionables

| ID | Disposition | Owner | Action |
|---|---|---|---|
| D5-W4B-01 | immediate | `autokernel-akx-program.md#track-autokernel-cross-workload-keep-gate` | Add a numeric-class column (INT-EXACT / FMA-CHAIN / FTZ-MULADD) to the L49 keep gate (`:L49 @ d6f22d3`). Never require "bit-exact vs ggml CPU" on FTZ-MULADD legs; use the pinned-GPU-config bit-exact check plus an FTZ-aware envelope. Add the bf16 vs bf16_1k switch (`mma.cuh:1286/1293`) as a canary config dimension. Keep probe products and C ≥2^-126. |
| D5-W4B-02 | immediate | `kernel-champion-and-promotion.md#track-autokernel-champion-aggregate` | FA P-tail FTZ bias probe on default RF7/PREC=0 (`fattn-gqa-verify.cu:250-252, 305 @ 32a68f0`). **Gate 1** (CPU, minutes): on real 32K/128K logits, compute the per-row fraction of `l` carried by p<2^-14. Stop on futility below 1e-6 on all shapes. **Gate 2** (if the median is ≥1e-4): an op case comparing PREC=0, PREC=1 and CPU; metric = mean signed relative error of \|O\| (lower is better). **Gate 3:** KLD at 32K, only if gate 2 exceeds the A/A floor. |
| D5-W4B-03 | immediate | `autokernel-akx-program.md#track-autokernel-cross-workload-keep-gate` | Two extensions to AKX-ALL-31.QDEC (`:L424`). (i) An offline zero-GPU count of dequantized values with \|x\|<2^-14 over the enumerated code×scale space of each served type; these are flushed on the f16-MFMA routes (`Q8_MF=2/4`, `ggml-cuda.cu:2382-2384`; gv7 V dequant). (ii) An FTZ-aware HIP mul_mat bound, reusing `fp16_ftz_aware_k_scaled_oracle`. |
| D5-W4B-04 | immediate | same as D5-W4B-01 | Read the MMA-Sim CDNA2 model and tests. Install it in an isolated venv. Run the CDNA2 equivalence test on the MI210 (about 1 h, one GPU slot). If it passes, adopt it as the CPU-side MFMA oracle for unit tests. |
| D5-W4B-05 | knowledge_only | `quantization-and-low-bit.md` | Record the vendor confirmation of MI200 FTZ, and that the MIOpen ALT_IMPL flags are convolution-only and inapplicable. Prefer scaling or f32 MFMA over an fp16→bf16 cast. |

## Dive-surfaced sources

| Source | Bears on | Settles | Recommend |
|---|---|---|---|
| arXiv 2609.14845, "Accurate Models of AMD Matrix Cores" (from the adversarial search) | 3570 | Independent corroboration or contradiction of the CDNA2 FTZ-MulAdd tree | ingest-and-dive |
| https://github.com/microsoft/MMA-Sim | 3570 | Model code and the equivalence harness for D5-W4B-04 | ingest-and-dive |
| arXiv 2512.07004, "Accurate Models of NVIDIA Tensor Cores" | 3570 | NVIDIA numerics only | decline |
| arXiv 2502.15999, SMT formalization of tensor cores (cited verbatim in 3570) | 3570 | Superseded by the 3570 bit-accurate models | decline |

**Adversarial pass:** 2 WebSearch queries for 3570.
- The hits are restatements: arXiv v1 HTML and alphaxiv. v1 scoped only CDNA2/CDNA3; v3 adds CDNA1.
- MICRO 2026 acceptance was not confirmed.
- No replication or criticism surfaced (provisional).
- An earlier study's MI250X-vs-MI100 FP16 discrepancy (par.nsf.gov) agrees with the CDNA2 order change. It is a restatement-level hit and was not read.

Artifact audit: clean
