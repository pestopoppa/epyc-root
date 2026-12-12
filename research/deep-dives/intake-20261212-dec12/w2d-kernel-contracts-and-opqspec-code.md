# w2d: Kernel Contracts (intake-3971) and OPQSpec code (intake-3972)

Wave-2 expansions of intake-3936 and intake-3948. Read depth FULL on the paper text (`fetched/intake-3971.txt`, including case studies, §8 and Appendix B) and on the OPQSpec repo at `b517aab` (all of `src/`, `configs/`, `docs/method.md`, README). `docs/OPQSpec-arXiv.pdf` was not text-parsed.

## 1. Kernel Contracts (2604.22032v1): verdict `investigate`

**Schema.** A contract has eight parts: id (`C-FAM-NN`, families PRC/ORD/CMP/EXC), scope, precondition, postcondition, tolerance (absolute, relative, ULP or elementwise), reference oracle (higher precision, alternate stack, or algebraic property), measurement protocol, violation signature.

**The brief expected a "per-silicon" schema. There isn't one.**
- The schema is silicon-agnostic.
- Silicon identity enters in two places only. One is the precondition's "environmental state (stack, version, flags)". The other is the `silicon profile` field of the §5.6 trace record.
- We have to add the per-silicon fields ourselves.

**Verification is measurement, not proof.**
- Each contract needs a three-state calibration: a baseline stub that fails visibly, a "bad" implementation that passes smoke tests but violates the contract, and a "good" one. If the protocol cannot separate bad from good, the contract is mis-specified.
- Tolerances must come from precision class, condition number and accuracy budget. Copying the measured error of the implementation under test is circular.
- Every algebraic clause must state its epsilon.
- Version-diff policy: always retest PRC-01, PRC-03, ORD-01, CMP-02, EXC-01, EXC-02. The authors say this set is heuristic, not derived from principle.
- Only one primitive is implemented, batched Freivalds (`ashiba-verify`, Apache-2.0). It was measured on Apple M5, MI300X and H100.
  - Batching is load-bearing: the naive matvec loop costs 200–2,900% overhead.
  - Sub-1% overhead needs n ≥ 16,384 (M5) or 32,768 (server GPUs).
  - There is a detection dead zone below the norm threshold.
- Case studies are re-readings of Wen et al. and robust-kbench. The FP8-accumulator contract is explicitly "synthesized".

**Gaps.** No gfx90a/CDNA2 and no CPU/AVX-512 measurement. All AMD numbers are MI300X on ROCm 7.0. Numerical contracts remain unverifiable, only measurable (§8.3).

### How it sharpens `AKX-PRIMITIVE-CATALOG-1` (gfx90a + AVX-512, respecting `op-ak-hold`)

Each catalog entry's receipt becomes a contract record:
- **Identity and target:** `id`, scope, `target` (`gfx90a` / `znver5`), toolchain revision and flags (the paper's "environmental state").
- **Inputs:** legal shapes and precisions as the precondition.
- **Oracle and tolerance:** reference oracle plus a tolerance derived from precision class.
  - MI210 has FP64 MFMA.
  - Zen 5 has FP64 on AVX-512.
  - So the paper's preferred FP64 reference is available on both targets.
- **Declarations:** denormal/FTZ policy and determinism class (`BITWISE` / `RUN_TO_RUN` / `NONE`).
- **Protocol and signature:** measurement protocol with held-out shapes, and the violation signature.
- **Calibration and trace:** a stub/bad/good triple and one JSONL trace line per check.

Hold compliance: these are documents plus one-shot paired checks. The proposal adds no autonomous loop, and `op-ak-hold` is present in `handoffs/active/holds.yaml`. Held-out shape sweeps are the paper's CMP-03 and match the catalog's "adversarial tails".

### Hardware principles, evaluated on both targets

| Principle | MI210 (gfx90a, wave64, 64 KB LDS) | Zen 5 (AVX-512, 1 MiB L2, 539 GB/s) |
|---|---|---|
| Batched Freivalds (3 skinny n×k matmuls) | Applies at matmul level. Expect MI300X-like high overhead at small n because skinny matmuls are bandwidth-limited. Not applicable to instruction-level primitives. Quantized MMQ needs a dequantized reference. | Applies, but skinny matmuls are DRAM-bound at 539 GB/s. Overhead unmeasured. |
| Tolerance from precision class, not from the implementation | Applies. BF16/FP16 MFMA with FP32 accumulate is the declared case (PRC-01). | Applies. VNNI int8 and BF16 dot (`vdpbf16ps`) accumulate widths should be declared. |
| Denormal/FTZ declaration (PRC-03) | Applies. Wave-level FP mode differs between kernel variants. Verify per build, not assumed. | Applies. MXCSR FTZ/DAZ is per thread and set by runtime libs. |
| Determinism class (ORD-01/02) | Wave64 reductions and atomics. Our opt-in `GGML_HIP_QSA_TOPK_SORT=1` is a determinism contract in all but name. | Fixed OpenMP chunking gives BITWISE. Dynamic scheduling is only RUN_TO_RUN. |
| Fusion equivalence (CMP-01) | Applies to fused HIP paths vs unfused. | Applies to fused AVX-512 kernels. |
| Held-out shapes (CMP-03) | Applies. Tile and LDS bank conflicts depend on shape. | Applies. Tail handling at non-multiples of 16 lanes. |
| OOB policy (EXC-02) | Applies. The paper's AMD silent-OOB evidence is MI300X. gfx90a is untested. | Applies. Scalar fallback tails. |

Local overlap: the catalog was proposed in d07 and is not yet implemented. This paper adds the field list and the three-state requirement.

## 2. OPQSpec repo (2612.16478): verdict `reference_only`

**License: none for the repo itself.**
- Only `licenses/ExLlamaV2.txt` (MIT) is present.
- `allocator.py` is adapted from ExLlamaV2.
- The PEARL-derived runtime has no license file.
- Treat the repo as all-rights-reserved: reimplement ideas, don't vendor.
- Checkpoints carry the Llama 2 Community License.

**Dependencies.**
- Runtime: `torch==2.4.0` (cu121), `transformers==4.41.0`, `accelerate==1.12.0`, `numpy<2`.
- Optional: `fschat==0.2.36`, `exllamav2 @ git+...@da07facd` (builds a CUDA extension).
- The repo is NVIDIA-only. Nothing in it runs on MI210 as shipped.

**Security (src and tests).**
- `subprocess` only re-invokes `sys.executable -m opqspec _stage`.
- `runpy` runs exllamav2's `convert_exl2`.
- No network code, no pickle/`torch.load`, no `eval`/`exec`, no base64.
- No injection text in README or docs.

**Scoring (`scoring.py`).** Per candidate sublayer: `0.6·exp(−relative error weighted by |ref|^1.5) + 0.1·exp(−KL at T=10) + 0.3·(cos+1)/2`, against FP16 reference activations.

**Allocator (`allocator.py`).**
- Slots are one attention and one MLP per layer. Granularity is sublayer, not tensor.
- Each slot offers candidate options of (total_bits, 1 − accuracy). The budget is `numel × bpw`.
- Search: 3 stages × 200 samples, 10,000 anneal iterations, cooling 0.998, temperature 2 → 1e-4. An error-norm exponent is swept over 1.5–3.5, then a greedy budget fill runs.
- The annealing core `ext_c.sim_anneal` is a compiled ExLlamaV2 extension and is not in the repo. The exact objective is inferred, not audited.

**Pre-verification (`pipeline.py`).**
- Window `M = min(gamma−1, max(1, floor(mean accepted length)))`.
- Draft (rank 0) and target run concurrently, with rollback on rejection.
- It assumes an independent FP16 draft and target.

### Transferability to `DRAFTER-MIXED-QUANT-TENSORTYPE-AB-1`

Confirmed: `--tensor-type-file` exists at `3443d45ce` (`tools/quantize/quantize.cpp:124,150`). The existing gate is ≥ +3% over the best uniform arm at d1k, acceptance within 1 pp of Q8_0 and exact SHA, with a futility look at block 2 of 4.

| Component | Transfers? |
|---|---|
| Composite sensitivity score (saliency-weighted error, KL at T=10, cosine) as a tensor ranker alongside our KLD+imatrix ranker | **Yes, as an extra arm.** It needs activations from a Q8_0 or BF16 reference. |
| Budgeted type assignment over {Q8_0, Q6_K, Q4_K, IQ4_XS} | **Yes, but trivially.** About 2 slots per layer is a small knapsack. DP or greedy is enough and no annealer is needed. |
| EXL2 candidates, GPTQ Hessians | No. |
| PQD scale distillation | No. It needs training, which is Colab-only and a separate decision. |
| Pre-verification scheduler | **Not in this A/B.** It needs concurrent draft and target on separate devices plus a rollback-capable runtime. DFlash2 and MTP drafters share target KV, so OPQSpec's independence assumption fails. This would be its own S1 runtime row. |

Caveats:
- OPQSpec's +6.7% MAT is at 3 bpw against an MSE-allocated EXL2 control. Our arms start from near-lossless Q8_0, so headroom may be much smaller.
- Both MI210 and Zen 5 dispatch per tensor by ggml type, so mixed types are legal on both. I did not re-verify the kernels in this slice. Per-arm speed must still be measured, because mixed types can fragment fused or graph paths.

## 3. Output summary

- Two entries (`discovered_via: dive`, `depends_on` the originating Wave-1 IDs) and two proposed tasks.
  - `AKX-PRIMITIVE-CATALOG-1-CONTRACT-FIELDS` (S1)
  - `DRAFTER-MIXED-QUANT-TENSORTYPE-AB-1-SENSITIVITY-RANK` (S2)
- Surfaced sources: `ashiba-verify` (medium), PEARL (low).

Artifact audit: clean for the OPQSpec repo (no suspicious scripts, network code or injection text). Findings: no OPQSpec license file, CUDA-only pinned dependencies, and `docs/OPQSpec-arXiv.pdf` not parsed. The arXiv HTML text of intake-3971 contained no injection content.
