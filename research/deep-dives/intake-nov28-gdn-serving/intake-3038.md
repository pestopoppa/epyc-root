# Inkling-2-Mini · GSQ-RCO GGUFs

intake-3038#record · Sweep 1. [Primary source](https://huggingface.co/ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF)

## Evidence

The four GGUF variants cover 2.75–3.50 average bpw. The IQ3_S card reports 87.86 vs 88.61 on a three-task xhigh average. GPU-resident weights are 10.50 GB for that variant, excluding KV and runtime buffers. Its gate/up inventory includes three IQ1_S tensors. The card reports 65% and 36% DSpark acceptance on just two prompts.

- RCO assigns each tensor a quantization type under a global budget. [Quantization procedure L171](https://huggingface.co/ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF/raw/f0da1097633dd7c2f5733e4077cff861be122245/README.md)
- The IQ3_S artifact recovers 99.2% of the reported base three-task average. [Results L104](https://huggingface.co/ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF/raw/f0da1097633dd7c2f5733e4077cff861be122245/README.md)

## Applicability and uncertainty

An allocation assigns one quant to a tensor, not each expert separately. The Base comparison is mixed NVFP4/MXFP8. IQ1_S, Q2_0, split residency and backend fallback need operator-level witnesses. These GGUFs do not isolate the effect of Inkblot adaptation, and two acceptance prompts do not predict local draft throughput. The independent matched-size IQ2 fidelity comparison does not reproduce the IQ3_S task suite.

Price IQ1_S and Q2_0 placement, host DDR5, PCIe, KV and scratch. A GGUF headline size cannot identify which expert kernels run on MI210 or the CPU. For CPU record AVX-512 support by tensor type and actual NPS4 placement.

Read extent — Full HF card and IQ3_S tensor inventory, revision f0da1097. No model weights downloaded or run.

## Derived actionables

**P3 · IQ23-SWAR-COVERAGE**. Classify live IQ2/IQ3 MMVQ and MMQ shapes and exhaustively compare the candidate byte-negation against their current signed decode before choosing a kernel variant.

Parity is already register-based. IQ4 codebooks, Zero/−128, and IQ1_S layers in the IQ3_S artifact cannot silently inherit the proof. Use the pinned tables and tensor manifests; hold out model/shape families. Save type/sign/code pairs and all mismatches, excluded types, row hits and static/dynamic instruction counts including spills. Baseline is existing popcount plus vector compare/subtract. Stage served work only if exact for all applicable pairs and measured decode time can beat A/A variation. For Zen 5 compare native lane masks and widening only on an actual CPU bottleneck.

Owner and inspected implementation — [quantization-and-low-bit](../../../handoffs/active/quantization-and-low-bit.md). llama.cpp b1e1864cb ggml/src/ggml-cuda/vecdotq.cuh::unpack_ksigns; IQ4-PERM-PLACEMENT; Inkling per-tensor type inventory.

**P6 · INK2-GSQ-BASE-SCREEN**. Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked.

The existing paired Inkblot attribution requires the same quant on both sides. A GSQ-RCO Base arm answers a different quality/placement question. A Base model can contain unsupported IQ1_S/Q2_0 tensors despite its headline type. Control against same Base checkpoint, same passes, tokenizer/template, sampling, native runtime, quantization and expert placement identified per tensor. Compare candidate allocation at matched bytes using held-out prompts, pre-sampler KLD/same-top and independent graded outputs; separate parse failures, caps, timeouts and fallback. Do not replace the matched Base/Inkblot pair. Retain raw outputs, draft vs non-draft and host embedding/KV/scratch costs. No source-reported task average counts as a local result.

Owner and inspected implementation — [model-evaluation-queue](../../../handoffs/active/model-evaluation-queue.md). INK2-MEAS-2, INK2-INKBLOT-ART/PAIR/SLOTS, INK2-MI210-PLACE-1 in model-evaluation-queue.md.

## Sources surfaced

Selected companions: [intake-3046#record](intake-3046.md) — GSQ-RCO model evaluation; [intake-3051#record](intake-3051.md) — Inkling 2 Mini in 8 GB and Hy4 Flash GGUFs. GSQ/RCO method families and Inkling base/DSpark antecedents already have records or coverage; no new training reproduction needed for model placement.
