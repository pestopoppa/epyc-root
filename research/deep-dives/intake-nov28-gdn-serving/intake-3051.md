# Inkling 2 Mini in 8 GB and Hy4 Flash GGUFs

intake-3051#record · Sweep 3. [Primary source](https://kaitchup.substack.com/p/inkling-2-mini-in-8-gb-and-hy4-flash)

## Evidence

The evaluator reports BF16-relative KLD 0.0970 for GSQ-RCO IQ2_S against 0.0592 for an equal-size 8.0 GiB UD-IQ2_XXS, and 0.0642 for 8.5 GiB GSQ-RCO Q2_K_XL. The corpus is 192 long natural-text/code samples. Different endpoints can give different rankings.

- The fidelity corpus contains 192 long samples. [What I’m Running Now, corpus](https://kaitchup.substack.com/p/inkling-2-mini-in-8-gb-and-hy4-flash)
- Six evaluated checkpoints were the evaluator’s own. [What I’m Running Now, disclosure](https://kaitchup.substack.com/p/inkling-2-mini-in-8-gb-and-hy4-flash)

## Applicability and uncertainty

An external evaluator also supplied six competing artifacts. This is an independent comparison to the model-card authors, not neutral task replication or a measurement of the highest-bit IQ3_S variant. Corpus dependence and artifact versions matter.

Price IQ1_S and Q2_0 placement, host DDR5, PCIe, KV and scratch. A GGUF headline size cannot identify which expert kernels run on MI210 or the CPU. For CPU record AVX-512 support by tensor type and actual NPS4 placement.

Read extent — Public original article at the November 28 snapshot; raw private logits and per-sample artifacts were not inspected.

## Derived actionables

**P6 · INK2-GSQ-BASE-SCREEN**. Freeze the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify a separately matched Base reference before any weights or compute are booked.

The existing paired Inkblot attribution requires the same quant on both sides. A GSQ-RCO Base arm answers a different quality/placement question. A Base model can contain unsupported IQ1_S/Q2_0 tensors despite its headline type. Control against same Base checkpoint, same passes, tokenizer/template, sampling, native runtime, quantization and expert placement identified per tensor. Compare candidate allocation at matched bytes using held-out prompts, pre-sampler KLD/same-top and independent graded outputs; separate parse failures, caps, timeouts and fallback. Do not replace the matched Base/Inkblot pair. Retain raw outputs, draft vs non-draft and host embedding/KV/scratch costs. No source-reported task average counts as a local result.

Owner and inspected implementation — [model-evaluation-queue](../../../handoffs/active/model-evaluation-queue.md). INK2-MEAS-2, INK2-INKBLOT-ART/PAIR/SLOTS, INK2-MI210-PLACE-1 in model-evaluation-queue.md.

## Sources surfaced

Expanded from [intake-3038#record](intake-3038.md).
