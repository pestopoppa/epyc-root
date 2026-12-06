# w3d - Harness Lens, EngramEdit, PyTorch numerical-accuracy (MI200 denormals)
Dive date 2026-12-06. Lane head 5d731fe. JSON: out/harnesslens.json, out/engramedit.json, out/ptnumacc.json.

## 1. harnesslens - huggingface.co/spaces/harness-hub/harness-lens (PARTIAL)
Read: README, harness.yaml for claude-code (v2.1.304), openhands SDK (v1.56.0), pi (v1.3.0), mistral-vibe (v3.0.1), opencode (v1.19.3); sampler and reasoning facts from the leaderboard harness-settings doc and changelog (the Lens has none). Note: hl-settings was registered under the Lens entry url but is a leaderboard file.

| claim | verdict | evidence |
|---|---|---|
| Lens is a line-anchored harness catalog, no sampler fields | CONFIRMED, narrowed | README; grep of five yamls finds no temperature/top_p |
| Tool counts: CC ~40, OpenHands 5, Pi 4, Vibe ~12 (board ran 10) | CONFIRMED | yaml tools headlines, settings doc |
| All use exact str_replace; Pi multi-edit + fuzzy fallback | CONFIRMED | edit_format headlines |
| Compaction triggers differ; likely rarely fire on a 1M window | PARTIAL | rules read, no firing counts |
| Only documented sampler gap: Vibe T=0.2 (16/48 vs 2/48 hangs) | CONFIRMED | changelog 2026-12-05; Pi's 4th->19th drop unexplained |

Best/worst on Qwen4 (board v0.1.16): Claude Code 62.1, OpenHands SDK 62.0, Pi 53.75 (19th), Vibe 48.3 (20th); 16 of 20 setups tie for rank 1, setup CIs about 13 points (d12).
Property table (all read):
| | Claude Code | OpenHands SDK | Pi | Mistral Vibe |
|---|---|---|---|---|
| sampler sent | none | none | none | temperature 0.2 |
| tools | ~40 | terminal, file_editor, task_tracker (+finish, think) | read, bash, edit, write | ~12 (10 on board); MCP/subagents via run_typescript |
| edit | str-replace, unique or replace_all | str_replace, whitespace-stripped retry | edits[] multi, fuzzy fallback | old/new exact |
| compaction | tool-output clearing then LLM summary, ~window-33K | LLM summary >240 events | LLM summary at window-16,384, keep ~20k | LLM handoff at 80% (board 256,000 cap) |
| reasoning | effort high via meter | effort high; reasoning_content resend patched on by the board | effort high | effort high |
Principles and hardware: harness properties are host-side Python/TS/Rust; no MI210 or Zen 5 constraint. Our slot differs from the board (GGUF Q8_0 on MI210/CPU vs FP8 SGLang on RTX PRO 6000), so ranks do not transfer. Port cost of an A/B: config switches in OpenCode/Pi, about 1 day plus inference window.
Answer to Q1: A/B-able on our OpenCode (primary) / Pi (fallback) shell: reasoning_content replay on/off; edit grammar (OpenCode str_replace with fuzzy replacers vs Pi multi-edit); tool-set size (11 vs 4); explicit sampler in config (the sampler grid itself is already filed in d12). Compaction is client-disabled in the spike (harness-program.md:81 @ 5d731fe), so not an arm.

## 2. engramedit - arXiv 2610.10533v1 (FULL, HTML)
| claim | verdict | evidence |
|---|---|---|
| Joint ridge solve on shared n-gram rows, 4 paraphrases, exact-n-gram additive vectors | CONFIRMED | Sec 3, B.4.3 |
| LongCat-Flash-Lite only; 2,000 edits (100/batch), 5,000 extended; MQuAKE 3,000 | CONFIRMED | B.4.1 |
| CounterFact Eff 99.5 / Gen 97.0 / Spec 85.2; ZsRE 97.3/93.7 | CONFIRMED | Table 1, case-level CIs |
| >96% pre-edit mean F1 after 5,000 edits, six tasks, n=100 each | CONFIRMED, weak | Sec 4.3, B.1; classification tasks only |
| Supports table-only, revertible edits | PARTIAL | C.3.1: disabling fact updates flips 5,228/5,850; 92.24% of regressions involve updated rows |
Versus Mubit (d12): same idea (table-only n-gram edit, additive), different model, method, metric, scale (2,000-5,000 vs 512 facts). It strengthens plausibility of table-only edits and exact reversal; it does not validate Mubit's 90.5% rephrase, 6/6 retention (n unpublished) or the Qwen4 table. No replication or criticism found by search (provisional); coverage is restatement.
Hardware: updates are small vectors added on lookup; works on Zen 5 (host gather + add) and MI210 (no MFMA). Generating edits needs backprop through the model (high cost); applying given edits is cheap.
Independent GGUF PLE-overlay check should measure: patched vs unpatched Q8_0, paired McNemar, same seeds; full198 (n=198) + IFEval (n>=200) + code slice (n>=100); KLD/top-p on the 10,240-token run; six-task EngramEdit protocol only as comparability with n>=500/task (n=100 cannot resolve 2 points).

## 3. ptnumacc - PyTorch numerical accuracy notes (FULL)
Exact statement: "On AMD Instinct MI200 GPUs, the FP16 and BF16 V_DOT2 and MFMA matrix instructions flush input and output denormal values to zero. FP32 and FP64 MFMA matrix instructions do not flush input and output denormal values to zero."
Covers: fp16 and bf16 V_DOT2 and MFMA, inputs and outputs; not fp32/fp64 MFMA; int8 not mentioned; PyTorch-scope text says only rocBLAS/MIOpen use them. Alternate FP16 path casts via BF16 (FP32 accumulate); none for BF16.
(a) Octave KV: MI300 decode widens V to fp16 denormals b*2^-24 into v_mfma_f32_16x16x16f16 (octave_decode_mfma_cdna.cu:L462 comment; dives w2a, d02). On gfx90a these flush to zero: path blocked. Use the prefill 1024+(x+128)-1152 widening; also P<2^-14 flushes, so the debias sum must use post-FTZ values (d02 L85-86). Not recorded in any handoff (grep: none); only dive d02's D6-OCT-04.
(b) Lane kernels: recorded already for EXL3 - FP16 weight subnormal FTZ in v_mfma_f32_16x16x16f16 (quantization-and-low-bit.md:197 and :280 @ 5d731fe; speculative-decoding.md:317 B-FTZ fix; wiki/speculative-decoding.md:886). bf16 flushes too per this page but bf16's range makes hits rare.
Zen 5: not applicable (AVX-512 fp16/bf16 behaviour is separate; not in this source).

## Derived-actionables ledger
1. OpenCode vs Pi Part 2 with reasoning-replay, edit-grammar, tool-set arms - harness-program.md#ufh-client-spike-1 - task.
2. Log/pin harness-sent temperature in the OpenCode config - same - task.
3. Independent GGUF PLE-overlay ability check (above) - memory-program.md#memrl - task.
4. General gfx90a denormal-flush keep-gate rule - autokernel-akx-program.md#track-autokernel-cross-workload-keep-gate - task (matches D6-OCT-04).

## Surfaced sources (<=3)
- https://arxiv.org/pdf/2610.21553 (search result title "Writability and the Pathway: A Controlled Study of Knowledge Injection into Addressed Memory", unread) - ingest-and-dive, possible independent comparator.

Artifact audit: clean
