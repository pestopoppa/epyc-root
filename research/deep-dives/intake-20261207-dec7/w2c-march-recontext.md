# W2C — MARCH (intake-3664) and ReContext (intake-3665) vs NoteBank (intake-3638)

Lane head `5f735f71884b8264fe1e19ae07d430ff69336808`. arXiv 2608.12435v1, 2607.02509v1; both read in full (HTML text; figures not inspected).

## Answer
**No. ReContext as published does not give NoteBank-like replay purely in the harness.**
- Replay half: harness-only. The prompt is [context; evidence; question].
- Selection half: needs attention weights from selected layer-head pairs (HF `output_attentions`). A text API to llama-server does not give these; export from our fork would be new work (inference, fork not inspected).
- It keeps the whole context, so no window, KV or state saving. NoteBank is for recall after the state has lost the text.
- No hybrid or recurrent model was tested.

A harness-only analogue (BM25 selection plus the same replay) needs no kernel work and no NoteBank code. It is neither paper's method and is untested on our models. NoteBank's own control favours BM25 over native routing at RULER 1M (pure GDN 64.0 vs 59.8, LoRA reader, top-1; d06).

## Comparison
| | NoteBank | MARCH | ReContext |
|---|---|---|---|
| Stores | sparse token spans + addresses | full recurrent states every C tokens | nothing persistent |
| Selector | GDN query/key vote, untrained | learned router | attention from last 8 prompt tokens |
| Weights | frozen (LoRA optional) | trained from scratch | frozen |
| Tested on | 1.3B pure backbones, Qwen3.5-9B | up to 793M | Qwen3-4B/8B, Llama3-8B |
| Code | unreleased | none found | MIT, not run |
| Qwen3.8 / Qwen4 use | after release or reimplementation | none | replay now; selector needs fork work |

## MARCH checks
- Gains over GDN and Log-Linear match Tables 1-3. A 24-layer Transformer is still ahead on LongBench (15.4 vs 14.9) and in-context retrieval (33.2 vs 23.3).
- Table 4: anchor spacing 2048 and the Fenwick 6-anchor row fall below plain GDN on SWDE and FDA (Fenwick 36.79 / 22.35 vs 45.0 / 31.4).
- Top-4 loses at 16K NIAH (31.21 vs 39.46).
- Efficiency figures are training only. No decode latency or bank size is reported.

## ReContext checks
- 0.24 -> 0.30 recomputes (0.242 -> 0.302). Gain is largest on the weakest baseline (Qwen3-4B, .133 -> .224), run with YaRN past its native window.
- Not uniform on Qwen3-8B: InfMC .63 vs vanilla .64.
- Thinking alone: Qwen3-4B vanilla with thinking (Table 2: NQ .08, PopQA .14, InfMC .69) is at or above non-thinking ReContext (Table 1: .08, .07, .55). Three datasets only.
- InfMC for nominally the same method: .55 (Table 1), .54 (Table 4), .50 (Table 6, R=2). Table 1 looks tuned per dataset (inference).
- One round (Table 6) is far weaker than two.
- Runtime +41% (44 -> 62 min), which the text calls slight.
- No BM25 or embedding-selection baseline, so the value of the attention selector over text retrieval is unknown.

## MI210 and Zen 5 EPYC (analysis, nothing measured)
| | MI210 | EPYC CPU |
|---|---|---|
| Text-only replay | checkpoint at context end, then prefill evidence + question; cheap relative to the base prefill | same; keeps the base prefix reusable |
| ReContext selector | fused FA does not hand back weights; needs a separate cue-row score pass over global layers per round | same pass is bandwidth-bound over the long KV |
| NoteBank | in-graph K/Q scoring per chunk (d06) | write-time scoring competes with prefill bandwidth (d06) |
| MARCH | would need a new op; per-token reads and HBM grow with anchor count | same, on DRAM bandwidth |

- Recurrent state cannot be truncated: keep replayed spans out of the cached base prefix.
- GDN layers give no attention rows, so ReContext's head list would have to be re-chosen among the hybrid's attention layers.
- `long-context-program.md` EA-POOL-SCREEN / KVC-GDN-SCORER-REPLAY-1 already question internal-score quality on the 27B. Those are eviction scorers, not ReContext's cue attention, so this is a caution only.
- `context-and-token-economy.md` concerns prompt size and tool output. ReContext adds tokens and time there.

## Derived-actionables ledger
| ID | Disposition | Owner | Action |
|---|---|---|---|
| W2C-A1 | proposed_task | long-context-program.md | Operator decision: text-only replay screen on Qwen3.8-27B (then Qwen4): prompt [context; BM25 spans; question] vs plain vs random spans vs repeated question, paired items at a length where plain leaves headroom. No kernel change. Stop at half the items if BM25 does not beat both controls. Separate from the NoteBank prototype hold (D06-A1). |
| W2C-A2 | gated_on_W2C-A1 | long-context-program.md | Only if replay helps: add an attention-signal selector arm (ReContext-style, global layers only). Needs score export in our fork; compare against BM25 on accuracy and added time on MI210 and EPYC CPU. |
| W2C-A3 | proposed_note | context-and-token-economy.md | Note that ReContext is not harness-only (needs attention weights) and does not reduce context tokens. |
| W2C-A4 | proposed_note | long-context-program.md | Add BM25 and thinking-on controls to the D06-A3 NoteBank prototype gates. |
| W2C-A5 | monitor | long-context-program.md | MARCH: reopen only on released weights/code or a frozen-backbone anchor variant. |

No handoff or intake-index file was edited.

## Dive-surfaced sources
- https://github.com/Yanjun-Zhao/ReContext — ReContext code (artifact of intake-3665)
- https://github.com/princeton-pli/DySCO — DySCO code (ReContext base, per README) (in intake index)
- https://arxiv.org/abs/2602.22175 — DySCO dynamic attention-scaling decoding (in intake index)
- https://arxiv.org/abs/2606.10650 — Dynamic linear attention (not found in intake index)
- https://arxiv.org/abs/2607.07386 — Sparse delta memory (not found in intake index)
- https://arxiv.org/abs/2607.25357 — Raven: sparse memory routing (in intake index)

## Provenance
Anchors: 5 per entry, verified against retained raw artifacts. Anchors check quote presence and one matching number, not meaning. The ReContext repo notes come from a web-fetch summary and are not anchored.

Artifact audit: clean
