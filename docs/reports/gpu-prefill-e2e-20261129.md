# 27B GPU prefill serving followthrough — no C23 fold

Both bounded comparisons completed on 2026-11-29. **Neither establishes a qualifying served gain. Retain the provisional C23 base at `5b1b1b733334e7ec703672b38d0ee085cd6f21b0`; neither proposal was folded or enabled.** Production remains v10.

| Feature | Median native prefill speed ratio | Paired range | Incumbent fresh-process A/A maximum | Disposition |
|---|---:|---:|---:|---|
| Direct I8PC→F16 staging | 1.020442× | 0.857572–1.225108× | 1.087730× | TIMING_UNRESOLVED_NO_FOLD |
| N512 FFN-down solution | 0.961513× | 0.909325–1.056063× | 1.060548× | AA_TIMING_UNRESOLVED; no keep/fold |

Higher ratios are better. The conversion whole one-token response ratio was 1.020429×; the declared whole-process-pair bootstrap interval was 0.862410–1.212736×. Its native-prefill interval was 0.862330–1.211092×. These six-pair diagnostic intervals are not a non-inferiority or accepted-work claim. N512 retained its four-pair observed range; no new confidence rule was introduced. A raw negative median is not proof of a regression against this repeat noise.

## Work and controls

The workload was one active request in the recorded np4 27B Q8_0/DFlash2 recipe, unified q8 KV, context393216, b/ub512, graph policy unchanged. Every primary request had exactly 1024 evaluated prompt tokens, cache0, and one emitted token. Three cold requests per fresh server supplied a visit median. Replication was by process pair, not by treating nested requests as independent replicates. Full one-token request wall and native prefill were the primary metrics; streaming TTFT and saturated multi-request throughput were not measured.

N512 used two A/A pairs and four reversed A/B pairs (12 complete process visits). Four unchanged C9/FTZ/zero/default-repeat operator controls and both exact served dispatches passed: 64 width512 calls used the intended solver, 64 width508 calls stayed incumbent and the width4 tail stayed packed. The existing width2048 override was preserved. These operator results do not establish an end-to-end keep.

Direct staging used two A/A pairs and six balanced A/B pairs (16 complete process visits). Five registered native arms passed exact output checks: default/OFF/ON and graph-OFF/ON, including actual capture/replay and changed input on replay. Existing width2048 controls passed. Actual serving used direct staging for 640 of 736 wide calls. The 96 legacy calls are 48 recurrent SSM-output activation views at each of widths512/508; the conservative view guard intentionally declines them. All 507 ordered full Tensile kernel symbols at each wide phase matched between OFF and ON, and all 128 named FFN-down ABI joins matched. The four-token tail retained the incumbent routes. Scored servers carried no trace interposer or per-call route logging.

## Fidelity and interpretation

N512's original strict attempt stopped before candidate timing when a third OFF Q256 repeat diverged at output token34 under the same input, sampler, prior requests, slot and cache geometry. The later timing diagnostic retained all quality observations and could never authorize a fold. The served activation-packing baseline is therefore not established as deterministic; this does not implicate the N512 treatment.

All 16 conversion visits differed from the retained parent under the strict token-plus-DF2-counter check;14 differed in generated IDs. The parent quality visit also had fewer preceding requests than the scored visits, so that comparison cannot identify candidate causality. This history limitation is preserved rather than presented as a kernel defect. Independent same-history OFF self-repeat already failed in the N512 experiment. No co-captured first-divergence margins were retained, and no numerical tolerance or noise ceiling was relaxed. Q256 decode/response metrics are descriptive when tokens or draft work differ, not accepted-work gains.

The existing speculative-identity workflow documents non-deterministic DF2 replicas, but is explicitly an agent-workflow guide, not a measurement amendment. Its historical tolerance was not borrowed. `n_probs` and `LLAMA_SPEC_DIAG_ACCEPT` change target acceptance/overlap paths on 5b1, so they cannot silently repair the original experiment. Any new fidelity qualification requires its own controlled instrument and model/artifact rule.

## Retained failures and continuation

All failed attempts remain immutable. N512 R4 failed OFF self-repeat; R5 stopped at a 6.1% A/A pair. R6 reused those two completed OFF controls and collected the ten remaining visits, preserving the noisy control instead of dropping it. Conversion R1's all-direct parser assumption was corrected by deterministic replay of the complete banked traces. R2 was withdrawn before scoring. R3 had an undersized visit budget. R4 completed seven visits, then its 3-second slot-status timeout expired during normal checkpoint cleanup. R5 extended only slot-status requests to the existing remaining budget (maximum 30 seconds), reused the seven complete visits by hash, retained the failed partial visit separately and completed the nine remaining visits. The incomplete visit was not fabricated into a complete observation. These repairs changed collection behavior, never the final 2% A/A or strict-quality keep requirements.

Both complete reductions independently replayed successfully. All owned native descendants retired; an independent KFD check was empty. The operator's no-reboot instruction was followed. Kernel sources, compiled binaries, request bodies, generated IDs and full private traces remain private; the public timing observations retain every included sample and receipt hash.

Private source bundles and all 1,057 archived evidence files are preserved outside temporary storage with a verified member manifest. [Archive custody](../../artifacts/analysis/v11-currentboot-20261128/gpu-prefill-served/PRIVATE-ARCHIVE.json). Same-day continuation exceptions used the existing operator-override mechanism bound to the exact row and source seal; no shared counter or family identity was edited.

[Full sanitized results and observations](../../artifacts/analysis/v11-currentboot-20261128/gpu-prefill-served/README.md).

Next: kernel owner retains the incumbent dispatches and C23 base. The local operator candidates and all negative/inconclusive evidence remain preserved; these experiments supply no C23 fold or +20% served claim.
