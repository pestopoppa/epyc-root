# d07-tqllm-basalt-engines (2026-12-06)

Pinned: tqllm `67c26c59175ab8866fd07104b252cd5365e6ba06` (v2.1.2, shallow clone), basalt `29b8870c7d1e83f3d7dfe54f61595151f1ea57e3`. Lane head `5d731fe`.
Both repos are single-commit clones. Read depth is PARTIAL for both; unread parts are listed in the JSON files `out/tqllm.json` and `out/basalt.json`.

## Entry 1: tqLLM (intake-3583)

### Claim table
| Claim | Verdict | Evidence |
|---|---|---|
| Card: 556.3 (8K), 335.1 (2K), 278.0 (fresh), prefill 4,903, Strata 194.4, 3.21x llama.cpp, llama.cpp 4,085 | NOT in repo (relayed from the card image) | Whole-tree grep finds none of these. The 2.1.2 card is an external PNG (tqllm.com). |
| Same config in 2.0.0 changelog | Author-measured | RTX 3090, unsloth Qwen4-35B-A3B UD-IQ4_XS, `--context 16384 --qsa-from 4096`, greedy, thinking off, single stream: plain 175.9-176.5; MTP (+40K vocab) 209.7-265.6 fresh chat, 256.7 coding, 303.4 (2K), 473.0 (8K); prefill 4,542 (2K) / 4,934 (8K). Harness not named (bench/relbench.py is Qwen3.8-27B only). |
| V100 97.3 | Mis-shaped | 97.0-97.3 is plain decode of TQ_XS (V100-SXM2 16 GB); MTP there is slower, 71.2-81.4. UD-IQ4_XS on V100 only has a gate pass. |
| M5 Pro 119.7 | Mis-relay | 119.7 is an RTX 3090 Qwen3.8-27B temp-0.7 draft-vocab line. M5 Pro Qwen4: 120.1 (native MTP), 108-109 DFlash2 (4K prompts). |
| "+40K draft vocabulary" | Trim, not extension | Draft head scores K rows of the existing head (llama-mtp-vocab-v1 list, 40,960 ids of 248,320); full head still verifies. |
| Tree verification | DFlash2-only | `tree_budget = min(7, ...)`, parent mask, greedy walk, chain fast path, single slot, no layer split, `TQFN_DFL_TREE`. |
| `--moe-host-mb auto` | Confirmed, two policies | See below. |
| Coherence gate | Confirmed, smoke test | See below. |
| 8K faster than fresh | UNEXPLAINED | No explanation in README/CHANGELOG/docs. |

### Mechanisms
- **Draft vocab vs PR #29143.** tqLLM: file of ids chosen from token frequency over local text (`tools/build_draft_vocab.py`), rows gathered from the existing LM head at load, argmax over K rows, map back to ids (`mtp.draft_ids[...]`), no scatter. PR #29143 (`pr29143.commit.diff`): a trimmed `output`/`shared_head_head` of `{n_embd, n_draft_vocab}` stored in the MTP GGUF plus a `d2t` tensor, with logits scattered into a `-inf` full-vocab tensor by `ggml_set_rows`. Same acceptance-vs-head-cost trade; tqLLM needs no new GGUF and skips the 248K scatter. Basalt additionally adds context rows (below), which neither has in the fixed list.
- **Tree verification.** DFlash2 selector lattice (top-16 candidates/position, rank-256 selector) feeds `best_first_tree` (nodes 15 default in the header, 7 used in the Qwen4 decode step); verified in one target pass; bit-exact with the chain. MTP path instead verifies a chain, optionally replaced by a copy draft (continuation of last-3-token match over prompt+output+recent requests) when it starts with MTP's first draft.
- **Expert spill.** Generic auto: host MiB = file bytes + 2 GiB headroom - free VRAM (0 if it fits); plus an auto 12% cache (256-1536 MiB) of recently used host experts. qwen35moe: least-routed experts by routing-count profile (`--moe-profile`, `FILE.experts`; no profile means an even share per layer), CPU threads (AVX2) serve host experts under `--exact off`. Qwen4/Flash-Next: per-layer slot profiles (40x256 profile shipped as constants), LRU banks, next-layer prefetch (ranks 1-3, up to 6), prompt-routed bank refill, and a miss-driven CPU pool (max 4 distinct experts per layer call, budget +1/-1 by whether the GPU was still busy). `--exact on` keeps pure-GPU bits; CPU vs GPU compute can flip near-ties, so `--exact off` is not reproducible run to run (stated in `decode_rules.hpp`).
- **QSA prefill.** `qsa_prefill_tc_k`: block per (kv head, query token), 12 heads as a 16x256 bf16 tile, 32 gathered keys per step, mma.m16n8k16 for S and PV, online softmax; indexer scores in bf16 hi+lo. Approximate; 0.19% top-k set mismatches; indexer gain GB10 128K 1,848 -> 1,887 tok/s. Opt-in on CUDA.
- **Coherence gate.** `tools/coherence_gate.py`: per matrix row start release tqserve; greedy thinking-off questions: Paris, 391, red/yellow/blue, plain-sentence heuristic (letters >= 70%, no 5-token repeat), 8.6K-token needle "7319"; then 4 different questions concurrently. Any wrong answer or crash fails. AGENTS.md rule 14 ties "supported" to it. No KL or perplexity threshold.
- **Why 8K > fresh.** Unexplained. Code shows copy drafts (match grows with context), differing fixtures, and QSA active past 4096. Do not generalize.

### Principles and hardware (MI210 / Zen 5)
| Principle | MI210 | Zen 5 | Port cost |
|---|---|---|---|
| Draft-only subset head, full-head verify | works (matvec + argmax in HIP; lane already has `LLAMA_MTP_DRAFT_VOCAB`) | works (already measured on CPU) | low; already integrated |
| Add context rows to list | works | works | low-medium |
| DFlash2 tree verify with parent mask | works (lane has DTREE/DFlash2 work) | works | existing |
| Miss-driven CPU pool, adaptive budget | n/a for Qwen4 on 64 GB HBM; works for larger models | tqLLM kernels are AVX2; lane has AVX-512 | covered by lane moe-cache cpu-share |
| Tensor-core QSA prefill | works with change (rewrite mma to MFMA 16x16x16/32x32x8; needs QSA indexer weights) | n/a | high, approximate, small gain |
| Known-answer gate | works (python) | works | low |

### Actionables ledger
1. Draft-vocab context rows re-test (task, speculative-decoding.md track speculative-decoding-mtp-refresh). Rationale: lane `draft_vocab_32k` lost -4.18 pp acceptance at d32k and was kept as a `<4k` opt-in (`speculative-decoding.md:L30-L37 @ 5d731fe`); Basalt's context rows target exactly that failure.
2. Copy-draft share as MTP diagnostic (monitor).
3. Known-answer gate pattern (knowledge-only).
4. MFMA port of QSA prefill (decline).

Dive-surfaced sources: https://akitaonrails.com/en/2026/12/04/llm-open-source-benchmark-qwen-4-35b-the-new-champion/ (independent llama.cpp Qwen4 5090 numbers per a search snippet; not read; ingest-and-dive).

Adversarial search: two queries found no reproduction or criticism of tqLLM or Basalt numbers (provisional negative; results were unrelated Qwen3.x MTP posts, which are not corroboration).

## Entry 2: Basalt (intake-3584)

### Claim table
| Claim | Verdict | Evidence |
|---|---|---|
| Blackwell only | Confirmed, narrowed | sm_120 x64; GB10/N1X sm_121 Arm64; optional sm_89 peer (`-DPEER_ADA`). AVX2 required, AVX-512 used if present. |
| Single pack bundles NVFP4, vision, MTP, DFlash2 | Confirmed | Also int8 dense, FP8 HC, int8 head, IQ4_NL PLE table, tokenizer. 46.2 GB is the old pack; current 34.4 GB. |
| "No Qwen4 numbers in repo" | Overturned | `docs/models/qwen4-35b-a3b.md` and 15 community JSONs. |
| 1,080 single-stream, 5,581 at 32 | Author-measured, narrow shape | RTX 5090 400 W, `--kv int8 --ple-io ram`; 1,080 is the structured-output fixture with DFlash2 (conversation 445, prose 369, no drafter 313); 5,581 is 32 concurrent 4096-token structured requests, ctx 16384. |
| 844.6 peak, 1,142 structured, 460-510 conv (5090, 66K) | Community row | One XniX JSON (844.6 / 1,142.9 / 509.7); not a peak (another 5090 row: 923.8 / 1,222.7 / 567.7). |
| 298.6 on 5070 Ti at 131K | NOT-FOUND | 5070 Ti rows 458-526 at 66K. |
| Drafters | Confirmed | MTP / DFlash 2 for Qwen4; DSpark is for DeepSeek, Inkling, ERNIE. |

### Mechanisms
- **Pack.** `.basalt`: 64 KiB header, up to 511 named sections with offset, size, SHA-256, 2 MiB aligned. Qwen4 sections: experts (NVFP4, GPTQ-style error feedback from per-expert input stats), `dense_i8`, `gguf` (PLE IQ4_NL, Q8_0 embedding), `hc_fp8`, `head_i8`, `mtp/*` incl. `mtp/draft_vocab`, `dflash2`, vision, tokenizer. KLD vs BF16 0.0721 mean, top-1 93.71% (205,459 rows).
- **Draft vocabulary.** MTP list 40,282 base ids + 65,774 added ids. DFlash 2 head scores base tokens + up to 1,024 context rows (anchor, prompt's latest 768); a head stored as int8 rows has no second copy, so drafts run over the whole head and are slower.
- **Experts and scheduler.** Experts not in VRAM sit in page-locked RAM (`resident-experts`, hottest first by a shipped profile, `resident-budget-gib`); if RAM is short, a file mapping reads from SSD. Adaptive tier: routing counts, rounds of up to 96 swaps (most-routed in, least-routed resident out), decay 0.85, every window; swaps change rounding, so output depends on history. 16 GB cards: experts that do not fit stay in RAM; 32 GB: all resident. On SSD for Qwen4: the PLE table (most of the file), read per 4 KiB row (`--ple-io direct`) or locked in RAM (`ram`).
- **Batching.** Up to 64 slots from an elastic KV pool; segment-aware kernels, one shared driver (`decode_batch`, graph per composition), 8-row verifier window on Flash-Next/Qwen4, draft rows shared by confidence; bitwise row-invariance contract and `tools/batch_identity.py`. The doc notes batching can be slower when experts are in RAM and that CPU expert kernels make a row's bits depend on co-batched rows.

### Principles and hardware (MI210 / Zen 5)
| Principle | MI210 | Zen 5 | Port cost |
|---|---|---|---|
| NVFP4 experts, TMA, NVDEC, FP4 products | blocked: no FP4 hardware (int8 MFMA could run int8 rows) | AVX-512 VNNI int8 only | not worth it |
| Draft vocab + context rows | works | works | low |
| Hottest-first resident experts + swap rounds | works (PCIe Gen4 H2D) | host side works | lane has ClassLRU/RankServe replays; low |
| PLE table on SSD per-row reads | n/a (llama.cpp mmap) | works | none |
| Row-tagged segment batching, identity tool | works with change (HIP kernels per segment) | partly | medium-high; identity test is cheap |
| Fixture-split reporting | n/a | n/a | zero |

### Answers to the operator's "Specifically"
Experts in host RAM with resident scheduling: yes, hottest-first plus adaptive swap rounds, details above. N-gram table on SSD: Qwen4's PLE embedding table. 32-stream batching design: documented in `docs/architecture/batching.md`; the 32-stream number requires all experts resident on 32 GB and structured output.

### Actionables ledger
1. Report conv/struct/prose splits with acceptance (knowledge-only).
2. Add Basalt's swap-round arm to lane residency replays (monitor; `deepseek-v41-flash-evaluation.md:L73-L85 @ 5d731fe` already has KEEP/ELDR/RankServe).
3. Greedy-identity check across slots with host experts (monitor).
4. Port engine/NVFP4 kernels (decline).

Dive-surfaced sources: https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2 (the drafter both engines use; ingest-and-dive).

SOURCE-QUARANTINE
url: https://raw.githubusercontent.com/jesdga95/basalt/29b8870c7d1e83f3d7dfe54f61595151f1ea57e3/docs/models/qwen4-35b-a3b.md
retrieved UTC: 2026-12-06T10:20:25Z
sha256 (first 12): 2bea440fbeb6
| Test | Drafter off | MTP | DFlash 2 |
| Conversation | 313 | 392 | 445 |
| Structured output | 313 | 529 | 1,080 |
| Prose | 313 | 346 | 369 |
Concurrent requests (1 / 4 / 8 / 32): 1,059 / 2,398 / 3,386 / 5,581
END SOURCE-QUARANTINE

Artifact audit: clean
