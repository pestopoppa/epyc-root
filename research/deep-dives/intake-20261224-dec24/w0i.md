# Stage-2 dive w0i — TensorBridge (run intake-20261224-dec24, policy stage2-quality/v1)

<!-- ENTRY: intake-4504 -->
## intake-4504 — TensorBridge: Bridging Microscaled FP4 Weights to FP8 Tensor Cores for LLM Serving

**Verdict:** adopt_patterns · **Relevance:** medium · **Read depth:** FULL (Abstract through Section 6, Algorithm 1, Tables 1–4, Figures 1–14, references)

### Core mechanism

TensorBridge addresses one problem: an NVFP4 checkpoint (E2M1 4-bit payloads, one E4M3 scale per 16 weights, one FP32 tensor scale) on a Hopper GPU, which has FP8 Tensor Cores but no FP4 operand. The usual options are A16 execution (Marlin), offline conversion to FP8, which doubles weight bytes, or re-quantisation to integer W4A8, which loses NVFP4's accuracy. The paper also shows that a per-group FP8 lookup table, as CUTLASS mixed-dtype kernels use it, costs as much traffic as FP8 weights at group size 16 (4 table bits plus 4 payload bits per weight). Their answer is to build the FP8 weight operand in registers just before each WGMMA.

Hopper CUDA cores cannot multiply FP8, so the authors use floating-point multiplication approximation (FPMA). For normal floats, adding the encodings (exponent and mantissa fields) with a bias correction approximates multiplication. If you shift an E2M1 magnitude left by two bits, its exponent and mantissa bits land in the E4M3 exponent and top mantissa positions. One byte add with the scale byte then gives the approximate E4M3 product, and one 32-bit add does four lanes. Three repairs make this safe:

1. **Range prefold.** A 448 scale times 6.0 overflows E4M3, so every scale byte has 0x1C subtracted offline. That is 0x14 for "divide by 6" plus the 0x08 identity bias. The ×6 goes back into the FP32 global scale. Scale codes below 0x1C become structural zeros; Table 1 puts this at under 1% of groups (at most 0.82%, on Llama-3.3-70B).
2. **Subnormal conversion (SNC).** The E2M1 subnormal 0.5 is recoded to magnitude code 000, so the same add yields half of the 1.0 result. True zero moves to the freed code 001 and acts as a zero marker.
3. **Zero masking.** PRMT builds the masks straight from the packed word, before unpacking, so zeros stay exact without branches.

All three repairs run once at load time (Algorithm 1). On an H100 they take 0.50 s for the 280 linear layers of Qwen3-14B, against 2.06 s to load the checkpoint. The error analysis is exhaustive. Of the 1,584 normal pairs that reach FPMA, 1,092 are exact and 484 are off by one ULP. Of the 198 subnormal pairs, only eight exceed one ULP, and all eight use scale codes 0x1C–0x1F.

The kernel is built around this bridge:

- **Operand swap.** It computes Y^T = W X^T, so the weight sits on the WGMMA A operand. On Hopper, A is the only operand that can come from registers. Tokens map to the flexible n dimension.
- **Two-level overlap.** Level one is a producer warp group that issues TMA loads, feeding two consumer warp groups. Level two is an issue-first consumer schedule: while the WGMMA for slice k runs, the consumer dequantises slice k+1 and loads slice k+2 from shared memory, so up to three WGMMA groups are in flight. The authors deliberately avoid a separate dequant warp group that would write expanded FP8 back to shared memory.
- **Preinterleaved layout.** A load-time "dual-MMA" permutation puts nibbles in the byte positions the FPMA add needs, and stores two k=32 sub-iterations next to each other. One 128-bit shared-to-register load then feeds two WGMMAs, which halves the load instruction count.
- **Workload-aware backend.** It computes the wave fill f = tiles / (waves × SMs). It keeps data-parallel tiling if f ≥ 0.85, switches to Stream-K if f ≤ 0.75, and in between applies a reduction-footprint budget.

### Quantitative results and ablations

**Accuracy (Tables 3 and 4).**
- The FPMA path reaches 71.98% average zero-shot accuracy across five models. BF16 scores 72.26, exact NVFP4A8 71.70, integer W4A8 71.39 and MXFP4 (round-to-nearest) 69.63.
- WikiText2 perplexity stays within 0.07 of exact NVFP4A8.
- Without SNC, perplexity rises on four of five models, by up to 0.41 on Qwen3-14B. The subnormal/zero repair is required for accuracy.
- The FPMA path scoring slightly above exact is within benchmark noise and should not be read as FPMA improving accuracy.
- The "Ours" accuracy rows emulate the bridge bit-exactly on an NVFP4 checkpoint from the authors' own GPTQ flow. The repo's default is the exact bridge (see intake-4505).

**Kernel speed on H100** (10 model-derived shapes × M ∈ {16, 128, 512, 4096}), geometric-mean speedups:

| Baseline | Speedup |
|---|---|
| cuBLAS BF16 | 1.91× |
| cuBLAS FP8 | 1.30× |
| vLLM CUTLASS W4A8 | 1.15× |
| NVFP4A16 Marlin | 2.62× |

Gains are largest at M=16 (2.4× over BF16), where weight bandwidth dominates.

**Serving in vLLM.**
- Offline geometric-mean throughput: 1.64× BF16, 1.09× FP8, 1.13× W4A8, 1.35× Marlin.
- At batch 256 integer W4A8 is marginally faster; TensorBridge is at 0.98–0.99× of it.
- Online ShareGPT runs saturate within 2.6–6.5% of W4A8, with the lowest low-load p90 TPOT.

**Ablation (Figure 14).**
- Prefill shape: the full kernel keeps 78.8% Tensor Core activity. Removing the issue-first schedule drops it to 74.4%. Removing the preinterleaved layout drops it to 61.7%, with ALU activity rising to 44.0%. **Layout is the bigger lever; schedule is second.**
- Decode shape (16 × 8192 × 28672): Stream-K raises DRAM utilisation from 36.5% to 58.8%; vLLM CUTLASS W4A8 reaches 39.7% on the same shape.

### Hardware transfer: MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8)

**FPMA into FP8 does not transfer, for a specific technical reason.** gfx90a has no FP8 MFMA. Its INT8 MFMA and FP16 MFMA peaks are also equal, so the reason Hopper wants an 8-bit operand (twice the Tensor Core rate of BF16, Figure 2) does not exist on our GPU. On MI210 the useful operand types are FP16/BF16, or int8 with scales applied afterwards, which is the current llama.cpp MXFP4 MMQ path.

What does transfer:

- **Register-resident dequant into MFMA operands (principle 1).** This transfers more easily than on Hopper. CDNA2 MFMA takes both A and B from VGPRs, so the operand-swap constraint disappears. The only layout choice left is putting tokens on the dimension whose size varies (the MFMA 16x16x16 or 4x4x4 shapes for small M). A wave64 lane holds 4 FP16 values per 16x16x16 operand, i.e. 2 VGPRs. One packed 32-bit word of 8 nibbles expands to 4 VGPRs of FP16, which is two MFMA issues per word. That matches the paper's "one wide load feeds two MMAs" pattern.
- **Encoding-domain scaling.** It changes form on MI210 rather than disappearing. For MXFP4 the E8M0 scale is a power of two, so applying it to an FP16 or BF16 operand is an exact integer add to the exponent field: no approximation, but it needs range clamping in FP16. For NVFP4-style E4M3 scales into FP16, gfx90a has packed v_pk_mul_f16, so an exact multiply costs one VALU instruction per two values. The FPMA approximation therefore buys much less than it does on Hopper. A cheaper alternative for group-16 scales is to align groups with the k=16 MFMA step and fold the scale into the FP32 accumulator.
- **Issue-first VALU/MFMA overlap.** This relies on independent VALU instructions issuing while a multi-pass MFMA executes on the same wave. CDNA2 MFMAs are multi-pass (16x16x16f16 is 8 passes), and the dependency rules only stall dependent reads, so overlap is plausible. It still needs to be measured with rocprof before we rely on it (ledger **w0i-A2**).
- **LDS budget.** 64 KB of LDS against Hopper's ~228 KB means fewer pipeline stages. This makes the paper's "keep expanded weights out of shared memory" rule more valuable on MI210: expanding to FP16 in LDS uses 4× the space of packed 4-bit.
- **Wave-fill backend.** The data-parallel vs Stream-K predictor carries over directly with 104 CUs replacing 132 SMs. llama.cpp already has `stream_k` in `mmq.cuh`; the paper's thresholds are a cheap rule to check ours against (**w0i-A5**).

### Hardware transfer: Zen 5 EPYC (AVX-512, NPS4)

The FPMA byte add maps onto AVX-512 `vpaddb`, and the PRMT zero mask maps onto `vpshufb`/`vpermb`. However, our CPU MXFP4 path already does an int8 VNNI dot product with the scale applied in FP32 after the reduction (`GGML_VEC_DOT_MXFP4_ZMM` in `ggml-cpu/arch/x86/quants.c`). CPU decode is memory-bandwidth bound, so building FP8/FP16 per element would add work without saving bytes. Value on the CPU is low, so that mechanism is marked monitor.

### Codebase grounding

- **EXL3 HIP kernel** (`/mnt/raid0/llm/llama.cpp` @ b50185a, `ggml/src/ggml-cuda/exl3.cu`): `load_tile` → `decode_lds` decodes trellis words to FP16 pairs and writes them, swizzled, into `__shared__` memory. `stage2_mfma` then reads them back as the B operand of `__builtin_amdgcn_mfma_f32_16x16x16f16`. This is exactly the expanded-weight shared-memory round trip TensorBridge eliminates. It also uses `__syncthreads` double buffering with no issue-first interleave. Both are concrete targets (**w0i-A1**, **w0i-A2**, **w0i-A3**).
- **MXFP4 table lookup** (`ggml/src/ggml-cuda/vecdotq.cuh`): `get_int_from_table_16` already uses `__builtin_amdgcn_perm`, the gfx90a counterpart of PRMT. The paper's trick of building zero masks from the packed word before unpacking therefore has a direct instruction analogue on our side.

### Recommendations

| ID | Action | Lane |
|---|---|---|
| **w0i-A1** | Prototype register-resident decode in the EXL3 MFMA kernel and measure against the current kernel at M=1–128 | INF-80 |
| **w0i-A2** | Add issue-first interleaving as an AutoKernel search dimension, verified with rocprof VALU/MFMA-busy counters | INF-65 |
| **w0i-A3** | Load-time preinterleave so one 128-bit read feeds two MFMAs | INF-80 |
| **w0i-A4** | Paper exercise first: encoding-domain MXFP4→FP16 dequant and its instruction count | INF-80 |
| **w0i-A5** | Check stream-k wave fill on 104 CUs, including run-to-run determinism | INF-65 |

Gates for any of these: KLD against the A/A floor, and tok/s with threads/np/ctx stated. Production kernels stay frozen; promotion is the operator's call.

**Expansion.** I recommend expanding AxCore (the parent FPMA paper) and Quant-LLM (bit-level FP16 construction, the closer analogue for MI210). LiquidGEMM is already in the KB as intake-2906.

<!-- ENTRY: intake-4505 -->
## intake-4505 — CLab-HKUST-GZ/atc26-tensorbridge (README + LICENSE)

**Verdict:** adopt_patterns · **Relevance:** low · **Read depth:** FULL (README.md in full, plus the Apache-2.0 LICENSE extra)

### What the repository is

The repository is the kernel library behind the paper: a CUDA/NVRTC GEMM for sm_90a with vendored CUTLASS 4.8.1 (BSD-3) under an Apache-2.0 licence. It provides:
- dense `fp8_nvfp4_gemm` and an `NVFP4Linear` layer;
- a MoE grouped GEMM with contiguous, masked and indexed routing (the indexed form is compatible with vLLM's `moe_align_block_size`);
- a vLLM 0.32 plugin selected through `additional_config.tensorbridge`;
- opt-in autotuning.

The README describes the bridge as "a few PRMT table lookups per four values". That is a refinement of the paper's mask/shift/add description, with table-driven byte construction replacing part of the arithmetic.

### Findings that change how the paper should be read

- **The default bridge is exact, not FPMA.** `bridge="exact"` is the default and feeds the exact E4M3 rounding of weight × scale for standard NVFP4 checkpoints, "at a few percent more time". `bridge="fpma"` is reserved for FPMA-aware checkpoints, i.e. the paper's. In practice, a stock NVFP4 checkpoint is meant to run the exact bridge, and the paper's FPMA accuracy rows describe their own GPTQ-prepared checkpoints. For our design work, an exact construction that costs a few percent is a valid fallback. The core lesson is the register-resident operand construction, not the approximation.
- **Same numeric constraints as the paper.** Scale bytes above 0x7E are rejected unless clamped, and groups with a byte below 0x1C are zeroed.
- **Non-determinism under Stream-K.** A dense call split into three or more Stream-K slices adds partials in arrival order and can drift by a few BF16 ULPs between runs. Data-parallel and grouped calls are deterministic. This matters for our determinism work: any Stream-K-like fixup in our MFMA kernels needs the same disclosure (ledger **w0i-A5**).
- **Dispatch discipline.** Configs come from a per-device-class rule, and unknown devices borrow the nearest class by SM count with a warning. Autotune is opt-in and tests the rule's config plus up to 15 legal neighbours with weights streamed from DRAM. It keeps a candidate only if it wins every round. This conservative "beat it every time" override is a good fit for the AutoKernel champion process.
- **Graph-capture safety.** MoE routing stays on the device, and `m` is only a hint, so calls can be captured in a CUDA graph. This matches our HIP graph-capture constraints.
- **Honest scope on serving claims.** The README says the vLLM MoE results include HT regressions and LL variability and that gains are shape-dependent.

### Hardware transfer and grounding

The repository has no ROCm/HIP path. WGMMA, TMA, programmatic dependent launch and NVRTC sm_90a builds are Hopper features that gfx90a does not provide, so the kernels themselves are declined on concrete technical grounds.

The patterns do transfer:
- **Exact-vs-approximate bridge choice at prepare time.** Maps onto our load-time recode for EXL3/MXFP4 (ledger **w0i-A1/A4**).
- **Rule-plus-conservative-autotune dispatch.** Fits INF-65 AutoKernel's per-shape champion tables.
- **Explicit determinism statement for split-K.** Fits our deterministic-serving work.

On the Zen 5 host nothing in the repository applies directly.

**Expansion.** The README's artifact tag at `revollllt/atc26-tensorbridge` (`atc26-ae`) is an alias fork of the same code and is recorded with decision `skip`, reason `duplicate_alias`. humming-kernels and vLLM are benchmark dependencies only.
