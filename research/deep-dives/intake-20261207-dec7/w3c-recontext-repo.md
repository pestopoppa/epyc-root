# W3C — ReContext repository (intake-3676)

Lane HEAD `5f735f71884b8264fe1e19ae07d430ff69336808`; repository HEAD `ea14e9e45e9dac7f333b754abf16521bf3a86e4e`. Partial static code review; no model run or independent benchmark reproduction. Repository license: MIT.

## Finding

The published selector is **attention-dependent**. `recontext/custom_mixin.py:1418` processes the final configured look-back tokens one at a time with `output_attentions=True`, averages selected layer/head weights (`:266`) and blends successive scores with decay (`:259`). It masks the configured candidate scope and uses top-k, nucleus, or hybrid selection (`:194`, `:1654`), then maps token positions to decoded sentence spans (`:388`). The Qwen3-4B configuration specifies 16 layer/head pairs and eight look-back steps. `custom_modeling_qwen3.py:200` falls back to eager attention when weights are requested. This is not a black-box harness selector.

`custom_mixin.py:1552` snapshots the context KV cache to CPU; each multi-round pass restores/reuses context, re-scores the replay-conditioned prompt, maps selections to sentences, deduplicates and searches backup ranks, then rebuilds original context + accumulated evidence + question (`:1636`, `:1708`, `:1819`). `run_eval.py:1370` constructs the required context/question boundary and invokes custom `rescale_generate`. Full prompt selection is supported, so later-round selected text can also come from replay/question; do not assume every configuration selects only original context. The original context remains in the reconstructed prompt.

Sentence mapping, normalized deduplication, logging and evidence-before-question assembly are reusable design patterns with an external selector. They are intertwined with PyTorch/tokenizer types, custom generation and cache machinery; there is no verified drop-in model-independent replay API. External retrieval plus replay is a different method and its benefit is unproven. README reports best average rank across eight 128K tasks on three backbones; the image table was not independently audited or reproduced.

## Derived-actionables ledger

| ID | Disposition | Owner | Outcome |
|---|---|---|---|
| W3C-A1 | proposed | long-context-program | Screen external-selector replay against full-context and matched added-token controls, with frozen inputs, per-item outputs, accuracy, latency, token costs, failure/abstention denominators, held-out examples and predeclared stop/promotion rules. |
| W3C-A2 | monitor | long-context-program | If A1 helps, evaluate selected-head attention scoring with matched controls and measured latency/memory; requires model integration. |

These are proposals for Stage 3 review; no handoffs were modified.

## Dive-surfaced sources

- https://github.com/Yanjun-Zhao/ReContext — inspected pinned source, artifact of intake-3665.
- https://github.com/princeton-pli/DySCO — acknowledged benchmark architecture; not inspected.
- https://drive.google.com/file/d/17Fyre8lgietQdu4UUtwEk5nCceInd_8w/view?usp=sharing — linked evaluation data; not inspected.

Three README claim anchors were verified against the retained page artifact and are in the accompanying JSON. Anchors verify quotation presence, not benchmark validity. Artifact audit: clean.
