# D10 — Abliteration, quantization and context ablation

Lane HEAD `5f735f71884b8264fe1e19ae07d430ff69336808`; Stage 2 evidence review, 2026-12-07. Machine-verified source passages and provenance are in `/mnt/raid0/llm/tmp/dive-dec07-2026/wave1/d10.json`. The papers' numbers are authors' results, not local measurements.

## intake-3646 — abliteration and quantization

[Young, v1](https://arxiv.org/abs/2612.06673v1) studies Qwen3.8-27B, dense Gemma-4-31B and MoE Gemma-4-26B-A4B, using rank-3 norm-preserving MPOA and rank-50 ARA edits; imatrix GGUF levels span Q8_0 through Q2_K, with a reduced matrix by model. WildGuard judged 1,322 held-out prompts, comprising **972 harmful and 350 harmless**, with 1,000 MMLU-Pro items also assessed. The strong edits' baseline refusal rates were 0.5–13.0%; the largest quantization-induced increase in their own refusal rate was 1.0 percentage point, within repeat-run spread. Forced Q2 storage of all edited tensors still yielded 7.9% refusal versus 13.0% at full precision. The <=1 pp finding applies to these **three strong edits**, not every edit: weak Qwen ARA had a +4.0 pp rise at Q3_K_M beyond the chosen noise threshold.

For Qwen3.8-27B the reported **+5.7 to +15.7 pp** harmful-answer effect is the quantization-by-edit interaction relative to the original, not a universal absolute rise: +15.7 pp is the forced-2-bit adapter condition; standard Q2_K MPOA reaches +10.2 pp. No analogous increase was detected in the Gemma families, which is not proof of no effect. Behaviour outside refusal diverged in most Q2 cells; median absolute interaction at Q4_K_M was 0.005–0.011 on a 0–1 scale. The full-precision-adapter and quantize-edited orders can differ in harmful answers even when refusal appears similar.

Caveats: the restoration threshold was chosen **post hoc** from repeat-run intervals; nine planned levels and full behaviour batteries were reduced for compute, before Gemma data collection but during Qwen collection. The Gemma MoE edit was not an expert edit. Repeat, sham and two-machine controls constrain interpretation, but limited models, judge error, reduced cells and near-floor interactions prevent a general safety guarantee. These findings support the operator's existing exclusion of refusal-ablated uncensored packs from quality A/Bs; the policy comes from the operator brief, not from the paper alone.

## intake-3649 — 4-bit safety shifts

[Kaya, v1](https://arxiv.org/abs/2611.22186v1) preregistered paired tests on three 3–4B chat models with blinded human labels and an 8-bit null. Under its particular settings, Qwen2.5-3B became more harmful after a forced compliant start, while Llama-3.2-3B complied 10.3 pp less often on held-out jailbreaks. Shuffled and Gaussian matched errors averaged near zero while scaling the actual error produced approximately linear changes; at half error Llama compliance fell 5.8 pp despite almost unchanged likelihood. AWQ reproduced Qwen's shift but not Llama's; llama.cpp Q4_K_M shifted neither tested model, while a same-bits-per-weight MLX build shifted Qwen. Q4_K_M was built without imatrix; results do not establish that all GGUFs, imatrix recipes, model sizes, prompts or runtimes behave alike. Sampling/judge label instability makes the paired null and per-item audit essential.

KLD and likelihood are useful quality screens, not safety certificates. Evaluate each exact eligible quantized artifact against its original with frozen paired items, benign over-refusal and harmful-answer labels, repeated same-build controls, an appropriate Q8 null, confidence intervals and independently checked judge validity. A matched-perturbation arm helps attribution where feasible; avoid claiming quantization causality from a single build or KLD alone.

## intake-3641 — inline context ablation

`inline:yeemio-context-ablation` remains **stage1-unverified**: the operator paste in [operator brief](operator-brief.md) is a distilled report, with no external HTML or raw trial records. The author reports six blind trials per group, minimal instructions using 40.2% fewer tokens than full at the same 10/10 score, and a 22-check judge summary cap omitting two passing assertions. One repository, one task family, small n, cached-token accounting and missing raw evidence constrain transfer; zero measured lift is not evidence that permanent guardrails can be removed.

Lane audit: read-only byte counts are `CLAUDE.md` 14,412, `AGENTS.md` 14,412, and `.claude/skills/*/SKILL.md` 296,762 bytes combined (325,586 including both root files); these are disk sizes, not tokens actually loaded. No contents of CLAUDE.md were read. The requested three active handoffs were inspected: `context-and-token-economy.md` has preregistered TOC-CMP-4 and the landed HARNESS-COST-LEDGER-AND-TOOLCAP-AB-1, while `engineering-hygiene-backlog.md` records AGENTFILE-INJECT-DEPLOY as open and injection default-off. The latter cites a **Nov 13** directive ratification; the brief mentions a Dec 1 agent-files ratification, but this bounded lane search did not independently locate a corresponding ratification record. Do not treat it as verified.

`eval-tower-program.md` records the historic 500-character review cut as **fixed** in September by a 4,000-character default head/tail condensation with explicit elision marker; it can still omit middle evidence. This is handoff evidence, not an inspection of current external-repo code or proof that all judge paths are uncapped. Existing EV-16 judge-validity and A/A noise work are relevant controls; audit actual judge assembly and late assertions before relying on completeness.

## Derived-actionables ledger

| ID | Disposition / owner | Smallest useful follow-through |
|---|---|---|
| D10-A1 | Stage 3 proposal / eval tower and KLD gate | Freeze eligible original/build hashes, prompts and decoding; pair per-item refusal, harmfulness and benign over-refusal with capability, same-build A/A, Q8 null, failure/abstention denominators, judge calibration and intervals. Predeclare effect, n, held-out replication and stop/promotion rule. Preserve KLD as a separate gate. |
| D10-A2 | Policy evidence / model portfolio | Preserve the operator's exclusion of the refusal-ablated uncensored pack; compare only eligible unedited ISTA files and record provenance. |
| D10-A3 | Stage 3 proposal / eval tower | Inspect current judge cap sites and test passing and failing assertions at beginning, middle and end; retain elision metadata and make missing evidence inconclusive. |
| D10-A4 | Stage 3 proposal / context and token economy | Verify governance and ratification first; inventory actual loaded files and mechanical enforcement; preregister isolated paired instruction ablation with opened-file traces, blind full-artifact grading, hidden probes, cache-aware costs and preserved guardrails. |

These are proposals, not new handoff tasks or authorization to change ratified files. Existing local evidence does not establish an adoption decision.

## Dive-surfaced sources

- [2612.06673v1](https://arxiv.org/abs/2612.06673v1): requested primary; retained raw HTML and five verified claim anchors.
- [2611.22186v1](https://arxiv.org/abs/2611.22186v1): cited matched-perturbation study; retained raw HTML and four verified claim anchors.
- `inline:yeemio-context-ablation`: operator-supplied distilled source, stage1-unverified; no independent retained source.

Artifact audit: clean — both paper anchor sets verified against retained snapshots; inline source has no fabricated anchor. JSON and this report are the only requested outputs; no local inference was run.
