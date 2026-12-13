# d06 — Qwen4-35B-A3B-Unbound v1.3 & Inkling-2-Mini-Base

- lane_head: b804b1e970e5852ecff83e37da81f34e9f800062
- Intake IDs: intake-3995, intake-3996 (Unbound, GGUF); intake-3997, intake-3998 (Inkling-2-Mini-Base blog, HF card); cross-ref intake-2798
- Source revisions: Unbound HF sha 95b2c526b02d7c4ae54b0aa171e1595f1b4888cb (2026-12-11); Unbound-GGUF sha 9d7d7a9d4d913c358be99a4e760ad3e44bdc8c09; Inkling-2-Mini-Base HF sha b733a3f3232b24bf3f8015d80ca16705d972d40a (2026-12-11); TM blog dated Dec 11, 2026.

## Claim audit
| # | Claim | Status | Evidence |
|---|---|---|---|
| 1 | Without a thinking budget ~21% of hard coding prompts at low effort return empty answers; fix `--reasoning-budget 5000` | CONFIRMED (vendor-reported) | 15 README, Recommended Settings and Honest Limits: "Without it, about 21% of hard coding prompts at low effort think until the token cap and return an empty answer." No n, prompt set or token cap given. The Honest Limits section also offers "high" effort or a larger max_tokens as alternatives. |
| 2 | v1.3 = "v1.0 output head on v1.2 body" | CONFIRMED | "`v1.3` is the `v1.0` output head on the `v1.2` body plus a light preference-tuning round". Head/body swap plus preference tuning, not a weight-average merge. |
| 3 | Card numbers: unboundBench v3 78.9% delivered, 0.2% refused; 0.0% stray Chinese; RP-Bench R4 4.19; HumanEval 96.34%; RULER-32K 100% | CONFIRMED as printed | All present verbatim. All are vendor-authored benchmarks. |
| 4 | Inkling base: 26.4B looped MoE, 3.4B active/pass, 5.4B over 3 passes | CONFIRMED | TM blog About section; HF card §3 (24 layers, middle 12 looped x3, top-8 of 128 experts). |
| 5 | 2/3 experts pruned then distillation-healed | CONFIRMED | Blog: "we pruned two-thirds of the model’s experts ... distilled from a larger internal base model". |
| 6 | Apache-2.0 | CONFIRMED | HF card header and §1. |
| 7 | Inkling-2-Mini retired from our serving stack Dec 10 | NOT-FOUND-IN-SOURCE | Not in fetched files (not expected there). Not visible in lane handoffs either: speculative-decoding.md:214 shows an Inkling2 DSpark port still active on 2026-12-12, and context-and-token-economy.md:165 lists it as Active Candidate. Taken as operator-stated; flag handoff drift to the operator. |

## Hardware applicability
- **MI210 gfx90a:** Unbound's headline serving recipes need Blackwell (NVFP4, b12x, sm_120). They are irrelevant here. The GGUF path would run via llama.cpp, but no EPYC-side measurements exist. Inkling base ships NVFP4/MXFP8 and gfx90a has no FP8/FP4, so a GGUF requant would be needed.
- **EPYC 9655:** Qwen4-35B-A3B is a 3B-active MoE, so CPU decode is bandwidth-bound and the card's GPU tok/s numbers do not transfer. Inkling's looped design reuses weights across passes, which favors cache residency. No measurement exists, and none is proposed.
- **Current code:** the orchestrator already has `repl_thinking_budget` and `thinking_budget_headroom` (tests/unit/test_thinking_headroom_fixed_caps.py:15). harness-program.md:739-741 (HARNESS-LOWBIT-TRACE-CENSUS-1) already measures non-termination on Qwen4-35B-A3B traces, so the 21% empty-answer finding adds nothing new to build. I did not check the `v13.1@b50185a54` llama.cpp tree for `--reasoning-budget` handling.

## Tier-2b adversarial pass
- Every number is a vendor self-report on vendor-built benchmarks (unboundBench, lang_408, RP-Bench with a vendor-chosen simulator and judge). No independent evidence was found in the fetched files. The GGUF card (intake-3996) restates intake-3995 and adds no independent evidence.
- The 21% figure is plausible, since low-effort thinking models often hit the token cap. It is still an unreplicated anecdote.
- Supply chain: Unbound is an abliterated/uncensored community finetune whose card says "no safety layer added back on". Under SEC-GGUF / Control-Boundary Lexotomy posture it gets no tool access. The card's tool-use scores (BFCL 94.0%) do not change that.
- Inkling base: TM states the distribution "partly reflects that of the larger teacher", so it is not a clean pretraining base. No standalone benchmarks are published.

## Derived-Actionables Ledger
| ID | Action | Owner | Posture |
|---|---|---|---|
| D06-A1 | Cite the 21% figure as corroboration in the HARNESS-LOWBIT-TRACE-CENSUS-1 inputs; no new run | harness-program.md | knowledge-only |
| D06-A2 | Serve or evaluate Unbound weights | harness-program.md | decline: SEC-GGUF, no tool access for abliterated weights |
| D06-A3 | Pull Unbound GGUF | quantization-and-low-bit.md | decline: same posture |
| D06-A4 | Inkling base as optional Colab research base | colab-training-program.md | monitor; not queued |
| D06-A5 | NVFP4/MXFP8 to GGUF port of Inkling base | colab-training-program.md | decline: no FP8/FP4 on gfx90a, no benchmarks |

## Dive-Surfaced Sources
| URL | Settles | Bearing | Rec |
|---|---|---|---|
| https://thinkingmachines.ai/model-card/inkling-2-mini/ | Post-trained Inkling 2 Mini evals and dangerous-capability evals | intake-3998 | decline |
| https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound/blob/main/docs/CHANGELOG.md | Per-version Unbound tables | intake-3995 | decline |

Artifact audit: clean
