# GSQ-RCO model evaluation

intake-3046#record · Sweep 2. [Primary source](https://github.com/IST-DASLab/GSQ-RCO-eval)

## Evidence

The publisher describes three GPQA-Diamond samples per question, ten AIME samples per problem and a problem subset added in LCB v6. vLLM can run dequantized BF16; the native GGUF path is separate.

- The AIME procedure samples each problem ten times. [§2 AIME](https://raw.githubusercontent.com/IST-DASLab/GSQ-RCO-eval/4c432654b91f55a8758f09a16f631898db95086a/README.md)
- The selected LCB tag restricts the suite to problems added in version 6. [§3 LiveCodeBench](https://raw.githubusercontent.com/IST-DASLab/GSQ-RCO-eval/4c432654b91f55a8758f09a16f631898db95086a/README.md)

## Applicability and uncertainty

Commands and sample counts constrain the comparison. Exact package versions, seeds and per-item outputs are absent. Probabilistic DSpark acceptance, greedy identity and native GGUF quality are different endpoints.

Price IQ1_S and Q2_0 placement, host DDR5, PCIe, KV and scratch. A GGUF headline size cannot identify which expert kernels run on MI210 or the CPU. For CPU record AVX-512 support by tensor type and actual NPS4 placement.

Read extent — Entire pinned 164-line README and tree listing; no raw model outputs or independent replication.

## Derived actionables

**P6 · INK2-GSQ-BASE-SCREEN**. Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked.

The existing paired Inkblot attribution requires the same quant on both sides. A GSQ-RCO Base arm answers a different quality/placement question. A Base model can contain unsupported IQ1_S/Q2_0 tensors despite its headline type. Control against same Base checkpoint, same passes, tokenizer/template, sampling, native runtime, quantization and expert placement identified per tensor. Compare candidate allocation at matched bytes using held-out prompts, pre-sampler KLD/same-top and independent graded outputs; separate parse failures, caps, timeouts and fallback. Do not replace the matched Base/Inkblot pair. Retain raw outputs, draft vs non-draft and host embedding/KV/scratch costs. No source-reported task average counts as a local result.

Owner and inspected implementation — [model-evaluation-queue](../../../handoffs/active/model-evaluation-queue.md). INK2-MEAS-2, INK2-INKBLOT-ART/PAIR/SLOTS, INK2-MI210-PLACE-1 in model-evaluation-queue.md.

## Sources surfaced

Expanded from [intake-3038#record](intake-3038.md).
