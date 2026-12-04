# Wave 1J: deep dive (read_depth: FULL, verification: dive-verified)

Full-source read of results tables, ablations and limitations for all three entries. All 12 claim anchors pass `check_quote.py` (exit 0, found=true, numeric_ok=true); claim_index matches key_claims[i]; every claim has a claim_corrections row.

| Entry | Findings and limitations | EPYC 9655 / MI210 applicability |
|---|---|---|
| intake-3458 | Fable 5/TB4: Claude Code 2.1× Pi cost, no detectable success gap. Table 27: extra $14.02/run = earlier responses 45%, output 25%, other prefix 17%, tool defs 6%, tool outputs 6%; on SWE-bench Lite the prefix is 88–94%. 18/23 Claude Code tools never called yet 31% of cost. Codex subagents 3.0× (TB2, Sol high) to 14.2× (TB-Sci) with no gain; tool-output cap −14 to −26% cost. Compaction ablation: Opus 5.5, 15 TB4 tasks only. Limits: public benchmarks (contamination), no UX/safety, 3 harnesses. | Harness-side token accounting; maps to our prefix/KV reuse economics, no device speedup claimed. |
| intake-3459 | 30 Qwen2.5-1.5B Countdown runs (PPO/GRPO/DAPO-style ×10 seeds); same-method spread 36.6–52.3 pts; no detectable method differences (Table 3). Strict GSM8K gain = format (45.7→95.7% recognized format explains 36.4/36.9 pts). 22/30 below lowest base pass@64 (90.8%), mostly by 0.04–4.24 pts; checkpoints sampled once. Limits: one model/domain, post-hoc entropy criterion, non-reproducible reruns. | Eval-methodology only. |
| intake-3469 | 9,374 SWE-bench Verified trajectories; length–failure reverses within task (resolved 44.0 vs 39.6 steps, 263/416, p=1.9e-9). Context-before-edit (ρ=+0.68), opening patch intensity (−0.78), validation (+0.50) are agent-level correlations over 19 agents. LLM dominates framework (85–93% vs 47–88% agreement). Limits: single run/task, observational, regex encoding, Python-only. | Trace-telemetry design input only. |

## Claim ledger

All 12 claims **CONFIRMED** (verbatim + numeric). Corrections: unaffected — 3458 c0; 3459 c0, c2; 3469 c0, c1, c3. Narrowed — 3458 c1 (Fable 5/TB4 Claude Code vs Pi only), c2 (Sol high-effort TB2), c3 (Opus 5.5, 15 tasks; ⅓ of 64.8K runs killed by repeated-compaction guard); 3459 c1 (finite budget, single-sample checkpoints), c3 (outcome-defined groups); 3469 c2 (agent-level, confounded with LLM).

HarnessTax’s 2.1× result is specific to Fable 5 and TB4; no detectable success gap is not proof of equivalence. Cache reads are discounted, not free; repeated context can grow roughly quadratically in calls before compaction. Preserve image processing and timeout controls while testing smaller harnesses. The paper reports 51% accumulated context and 25% output for the specified extra-cost comparison; test local prices and runtime separately.

RLVR pass@64 is finite-budget coverage, not proof of lost underlying capability. Training prompt, scoring, decoding and seeds are evaluation dimensions; short responses or entropy alone are not deterministic checkpoint rejection rules. Behavioral findings are observational, single-run-per-task, and should not be used as causal intervention claims.

## Derived actionables

| ID | Owner | Proposed screen |
|---|---|---|
| D4-1J-01 | handoffs/active/harness-program.md | Record per-call prefix, cache reads and writes, accumulated context, output, tool and subagent costs; compare paired harness variants with success and failure denominators. |
| D4-1J-02 | handoffs/active/context-and-token-economy.md | Run controlled tool-output and compaction threshold ablations with quality and latency guardrails before slimming context. |
| D4-1J-03 | handoffs/active/eval-tower-program.md | Evaluate base and all eligible checkpoints over multiple training and sampling seeds, pass@1 and finite-budget pass@k, with fixed prompts, held-out items and raw per-item outputs. |
| D4-1J-04 | handoffs/active/autopilot-program.md | Add strict versus flexible scoring, prompt perturbations and truncation/invalid denominators to checkpoint-selection evidence; retain base and per-seed results. |
| D4-1J-05 | handoffs/active/eval-tower-program.md | Add action-and-outcome trace categories for locate, edit, re-edit, validation pass/fail, syntax/import/runtime errors and missing telemetry; compare within task across repeated seeds. |

Each screen needs frozen inputs, current baseline, raw item outcomes, held-out window, all failure/invalid/abstention denominators, and a predeclared stop rule. AutoPilot remains held.

## Dive-surfaced sources

- arXiv:2608.01347 — Weinberger & Hozez 2026, *Prompt-induced waste in coding agents* (Claude Code sends 12–15× Pi's fixed prefix; effort-level waste). Not in intake index → ingest-and-dive. Other cited harness papers (2508.21433, 2610.04433, 2602.11988, 2609.20804) already ingested.

Artifact audit: clean
