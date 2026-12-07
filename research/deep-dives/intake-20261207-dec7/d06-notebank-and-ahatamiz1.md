# D06 — NoteBank family (intake-3638/3639/3640) and @ahatamiz1 commentary (intake-3642)

Lane head `5f735f71884b8264fe1e19ae07d430ff69336808`. Paper arXiv 2610.15715v1.

## Verdict
Keep `worth_investigating`. The headline numbers match the paper. The case for our hybrids is weak so far (+1.1 / +3.2 on Qwen3.5-9B), and there is no code.

## Mechanism
- Chunk C=512 (GDN, GDN-2) or 256 (Mamba-2). Up to W=2 sentence-bounded spans of at most B=64 tokens, picked by GDN key distinctiveness.
- Address: 16 fixed random coordinates of the query vector per layer-head channel. Each channel votes for one note.
- Read: process the question on a copy of the state to route, then on a second copy replay the top-R notes and the question.

## Claims checked
| Claim | Result |
|---|---|
| RULER 1M GDN 1.7 -> 70.3; GDN-2, Mamba-2 gains +66.6, +37.8 | matches |
| FLOPs <=0.025% | matches (0.0171-0.0250%), analytical only |
| 74.5 MiB vs 192 GiB | arithmetic checks; comparator has no KV-head sharing (about 48 GiB with 32q/8kv) |
| H100 125.11 -> 140.64 s (+12.4%), 2.93 -> 3.27 GiB | matches; 1.3B GDN, bs1, 32 new tokens |
| Qwen3.5-9B LongBench-v2 46.1 -> 49.3, MAB 55.7 -> 56.8 | matches; top-8 / top-4; top-1 equals plain on MAB; no CIs |
| LongBench-v1 GDN 15.49 -> 16.07 / 23.03 LoRA | matches; LoRA without NoteBank is already 22.72 |
| Fig. 5a writer misses | true for GDN; Mamba-2 loses much to routing |
| Oracle retriever | GDN 75.0 -> 75.7; Mamba-2 40.4 -> 61.6; LongBench QA +0.54/+3.47 GDN, +3.01/+17.34 Mamba-2 |
| 16M: 1.4 -> 69.0 (README) | image only, not in v1; curve disagrees with Fig. 3 at shared lengths |

BM25 on the same archive beats native routing on RULER 1M (GDN 64.0 vs 59.8, Mamba-2 52.7 vs 37.6; 87 ms CPU vs 26 ms H100; LoRA reader, top-1).

## Where the latency goes (dive inference, not a paper result)
0.722 added TFLOPs / 2.759 GFLOPs per token is about 262 token-equivalents of question plus replay. At the plain run's average rate (about 1M tokens in 125 s) that is tens of ms, against 15.5 s added. The overhead also stays at 10.6-13.2% across lengths, where a fixed replay cost would shrink. So most of it is probably per-chunk write work in their implementation. This contradicts "the real cost is the replay pass".

## Commentary cross-check (intake-3642, stays stage1-unverified)
| Statement | Result | Detail |
|---|---|---|
| ~512-token chunks | qualified | C=512 for GDN/GDN-2, 256 for Mamba-2; Qwen3.5-9B value not stated |
| copies a couple of distinctive tokens per chunk | wrong wording | up to W=2 sentence-bounded spans of at most B=64 tokens |
| 16 random 'confidantes' per layer-head channel | verified | paper: d_rho=16 random query coordinates, fixed, untrained |
| channel vote, replay as tokens, no external retriever | verified | Eq. 5-6 |
| 1M: GDN 70.3, GDN-2 ~68, Mamba-2 ~38 | verified | text gains +68.6/+66.6/+37.8; Fig. 3 |
| 4K GDN-2 48% -> 65% | verified (plot read) | Fig. 3b |
| single-needle 93-98% on every backbone | wrong | only single_1 (gains +98/+96/+93); single_2/3 gains 69-97 on GDN/GDN-2, 38-39 on Mamba-2 |
| multi-fact 25-35 (GDN-2), ~60 (GDN and Mamba-2) | partly wrong | GDN-2 +25/+35 and GDN +60/+62 hold; Mamba-2 is +14/+19 (Fig. 6 gains, best replay budget) |
| Qwen3.5-9B 24+8 blocks, 384 channels, YaRN, 46.1->49.3, 55.7->56.8 | verified | C.1, Table 2 |
| oracle GDN 75 -> 75.07 | wrong | 75.0 -> 75.7 |
| oracle Mamba-2 40 -> 61 | approximately | 40.4 -> 61.6 |
| re-query after replay untested | consistent | paper has no such experiment |
| remaining misses are writer misses (Fig. 5a) | GDN only | Mamba-2 has a large stored-but-unretrieved gap |
| ~1 MiB host text; GPU 24 MiB GDN, 37 MiB GDN-2 | verified / derived | 24.4 and 0.98 stated; GDN-2 follows from 288 channels |
| routing 26 ms at 1M on H100 | verified | includes question probing |
| the real cost is the extra replay pass | not supported | dive inference: replay plus question is about 262 token-equivalents, versus 15.5 s added |
| sliding-window hybrids should benefit more | author opinion | not tested |
| code not released | verified | README |

## MI210 (gfx90a)
- Address matmul: small. At C=512, W=2 there are about 4.1k notes per 1M tokens; 384 channels x 16 x BF16 is about 48 MiB. gfx90a has no BF16 constraint that blocks this. No MI210 timing exists.
- Write path is the risk. K and Q from every GDN layer must be normalised and scored per chunk. Do it in-graph; reading them back to the host would move a very large volume. Exporting these tensors is new work in our fork, and its interaction with GDN fusion and HIP-graph capture is untested.
- Replay: |Q| prefill for routing, a state snapshot/restore, then at most R x B + |Q| prefill. Recurrent state cannot be truncated, so a checkpoint at the question boundary is required.
- Qwen4 / Qwen3.8: GDN layers can supply addresses; attention layers keep their KV, so there is no KV saving. Qwen4's sparse attention under replay is untested. Channel counts must be read from each GGUF.

## Zen 5 EPYC CPU (AVX-512, NPS4)
- The archive (int32 token IDs, about 1 MiB per 1M) and BF16 addresses fit trivially in host RAM; VDPBF16PS suits the vote. Not measured.
- Write-time scoring competes with prefill for memory bandwidth; keep it on the same NUMA node as the layer.

## Fit with the handoffs
- kv-cache-program: the state at the question boundary is a reusable prefix checkpoint. The archive would have to follow a slot through save, restore and fork (KPF lane). Replayed tokens must not be cached as part of the base prefix.
- long-context-program: YARN-1M asks what is published on GDN retention past training length; this is one data point (pure GDN). A replay source for evicted attention spans is an idea to test, not a paper result.

## Derived-actionables ledger
| ID | Disposition | Owner | Action |
|---|---|---|---|
| D06-A1 | monitor | long-context-program.md | Watch NanboLi/NoteBank for code or a peer-review decision; no prototype before release (operator steering). |
| D06-A2 | proposed_note | long-context-program.md YARN-1M | Record as published evidence on GDN retention past training length: pure 1.3B GDN falls to 1.7% RULER at 1M; this does not transfer directly to hybrids with full attention KV. |
| D06-A3 | gated_on_D06-A1 | long-context-program.md + kv-cache-program.md | Prototype gates: paired plain vs NoteBank vs BM25 on the same archive on Qwen3.8/Qwen4 at matched context; time write, state snapshot/restore and replay separately on MI210 and EPYC CPU; keep K/Q scoring in-graph; test an evicted/windowed-attention arm. |
| D06-A4 | intake_correction | research/intake_index.yaml | Apply d06 entry notes: oracle 75.7, single-needle and Mamba-2 multi-fact errors, 16M image-only, shallow-clone commit count. |

No handoff or intake-index file was edited.

## Dive-surfaced sources
- https://arxiv.org/abs/2607.02303 — HOLA exact memory for linear attention (already in KB)
- https://arxiv.org/abs/2602.24281 — Memory Caching (already in KB)
- https://arxiv.org/abs/2407.05483 — Just Read Twice (already in KB)
- https://arxiv.org/abs/2605.22791 — Gated DeltaNet-2 (already in KB)
- https://arxiv.org/abs/2608.12435 — MARCH content-routed state anchors (not found in intake index)
- https://arxiv.org/abs/2607.02509 — ReContext evidence replay (not found in intake index)

## Provenance
Anchors: 5 (intake-3638), 3 (intake-3639), 2 (intake-3640; the 16M claim has no text anchor). Figure readings come from the v1 PDF (sha256 cd69f19f8720263ab233df286f8e132199bb328ec092de9e060f3fc24da68102), outside the anchor store.

Artifact audit: clean
