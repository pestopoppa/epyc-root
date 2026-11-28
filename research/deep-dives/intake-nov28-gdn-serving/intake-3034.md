# hip: pure-register SWAR carry-free IQ2/IQ3 sign negation

intake-3034#record · Sweep 1. [Primary source](https://github.com/ggml-org/llama.cpp/pull/33207)

## Evidence

The author enumerated 2,228,224 GPU combinations with zero sign-decode mismatches. IQ3_S GEMV improved 22.63% and IQ2_XXS 19.76% on RX 9070 XT. On the model pp512 test the candidate achieved 1241.07 against C1 1132.74 and C2 1244.23 tok/s. Separate these controls when interpreting the headline.

- A word-level XOR and add implement signed-byte negation for the supported nonzero grid. [sign negation helper L331](https://raw.githubusercontent.com/JVCSampaio/llama.cpp/a3d75cb79f56a4325be4758cfc179031a6c164b6/ggml/src/ggml-cuda/vendors/hip.h)
- The GPU sign test found zero mismatches in 2,228,224 combinations. [Correctness verification](https://github.com/ggml-org/llama.cpp/pull/33207)
- The upstream base already computes parity with popcount. [base unpack_ksigns L100](https://raw.githubusercontent.com/ggml-org/llama.cpp/6d8a8886fa44a4a404c58ace93052ea680193981/ggml/src/ggml-cuda/vecdotq.cuh)

## Applicability and uncertainty

Upstream base and C22 already use register popcount and byte broadcast in unpack_ksigns. The incremental change is carry-free signed-byte negation for the nonzero grid. Reductions in instructions and zero observed mismatches have different scopes from model speed. IQ4, signed minima, and zero-valued codebooks need their own valid algebra. Against C2 alone, tg128 is +2.32% and pp512 is −0.25%. The published +6.19%/+4.42% uses the mean of the two drifting controls.

MI210 can express XOR/add and popcount in VGPRs. A workgroup constant lookup may still diverge by lane, but do not credit removing that lookup where the incumbent already uses popcount. Zen 5 can apply equivalent byte masks across vector lanes after validating each grid and signed range.

Read extent — PR body, changed vecdot/MMQ/HIP header and immutable upstream base; RDNA4 measurements and gfx942 ISA, no MI210 run.

## Derived actionables

**P3 · IQ23-SWAR-COVERAGE**. Classify live IQ2/IQ3 MMVQ and MMQ shapes and exhaustively compare the candidate byte-negation against their current signed decode before choosing a kernel variant.

Parity is already register-based. IQ4 codebooks, Zero/−128, and IQ1_S layers in the IQ3_S artifact cannot silently inherit the proof. Use the pinned tables and tensor manifests; hold out model/shape families. Save type/sign/code pairs and all mismatches, excluded types, row hits and static/dynamic instruction counts including spills. Baseline is existing popcount plus vector compare/subtract. Stage served work only if exact for all applicable pairs and measured decode time can beat A/A variation. For Zen 5 compare native lane masks and widening only on an actual CPU bottleneck.

Owner and inspected implementation — [quantization-and-low-bit](../../../handoffs/active/quantization-and-low-bit.md). llama.cpp b1e1864cb ggml/src/ggml-cuda/vecdotq.cuh::unpack_ksigns; IQ4-PERM-PLACEMENT; Inkling per-tensor type inventory.

## Sources surfaced

Implementation and tests reviewed within the primary source. No further independent source was selected.
