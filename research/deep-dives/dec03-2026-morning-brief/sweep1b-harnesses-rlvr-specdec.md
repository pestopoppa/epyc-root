# Sweep 1B — Harnesses / RLVR / Speculative Decoding / Looped LMs / Long Context (2026-12-03)

Sources: intake-3348..3363 (dive-verified), intake-3369..3370 (stage1-unverified, quarantined). Data: `/mnt/raid0/llm/tmp/dive-20261203/stage2/sweep1b.json`.

## FreeHand (3348-3350) — worth_investigating
- The harness has a ~200-word descriptive prompt, a single `bash` tool, a transcript the model can edit itself, and a per-turn meter (context, tokens, cached share, cost, elapsed time).
- Frontier results: beats Codex / Claude Code / Gemini CLI in 11/11 settings, +5.1 pts at −49% cost; the other harnesses take 17–62% longer.
- **Lower-tier reversal:** on all three lower-tier models the first-party harness wins by **5.1–6.7 pts** (Terminal-Bench 4). Our local workers are lower-tier, so this is the "crutch" side. **Do not strip scaffolding from local roles.** Possible uses: an A/B arm for frontier-escalation lanes, and porting the meter-feedback idea on its own.

## JAZ (3351-3353) — adopt_patterns
- One `invoke` primitive. The LLM writes code that can call `invoke` recursively. Inputs and REPL history are REPL variables. Hooks provide ReturnType, budgets and RecursionLimit.
- Results: beats Letta/MemGPT on recall-heavy StuLife and matches ACE on AppWorld, both "at a fraction of cost". **That cost is USD over API models, not tokens.** Self-routing and escalation across models are not evaluated. Recursion is unbounded by default.
- Operator angles:
  1. **REPL egress:** sub-agent results come back as REPL variables rather than text. This fits our plan to give GPU models REPL access.
  2. **Compact escalation:** nested `invoke` plus a per-call `ConfigOverride(llm=...)` plus a separate budget gives a clean escalate-to-bigger-model primitive.
  3. **typed_decisions callable:** `invoke(ReturnType(T), ...)` is a direct template for a typed-decision function with built-in validation.
- Next step: prototype against llama-server through the LiteLLM backend.

## PocketRL (3354-3355) — worth_investigating
- **ActGRA:** projects each layer's gradient and optimizer state onto a QR basis fitted to that layer's input activations. **BF16 weights + a 4-bit (half-byte) rounding remainder**, and the same weights serve rollouts. 7B persistent memory drops from 113 GiB to 18 GiB. A 7B run on one RTX 5090 takes 7.3 h and costs $4.71.
- **MI210 memory math (my estimate):**
  - 7B: about 18 GiB persistent, so it fits on 1×MI210 (64 GB) with headroom for rollout KV.
  - 27B: about 54 GiB of BF16 weights, plus about 13.5 GiB of remainder, plus a small optimizer state, comes to roughly 70 GiB. That needs **2×MI210**, not 1.
- **Blocker:** the code is CUDA-only (CUDA 12.8 PyTorch + vLLM), and ROCm is not mentioned anywhere. Porting effort is unknown.

## SubQ Savant / 1.1 Small (3356-3357, 3370) — monitor
- All numbers below are vendor-reported:
  - Savant: 92.6% RULER at 4M, TTFT 45 s at 4M and 10.28 s at 1M, $0.10/$0.50 per M tokens.
  - 1.1 Small: near-perfect NIAH to 12M; at 1M, 64.5× less compute than dense attention.
- Closed weights, API-only, no paper, so there is no local path.
- The thread (3370, **unverified vendor claims**) adds 575× fewer FLOPs per layer and "GDN needs dense attention". That second claim is self-serving positioning.

## Vibe Inference checklist (3369, unverified author claims)
- The author names three shortcuts that inflate tok/s:
  1. Spec decode on predictable workloads.
  2. Undisclosed KV-cache precision.
  3. Flattering arithmetic: excluding prefill, counting accepted draft tokens, calling a single stream "throughput".
- The checklist (workload / precision / procedure) already matches our shape-with-numbers rule. Use it as a review lens only.

## Spec decode: FreeLong / Cadence / LinearSpec / PR #33373
- **FreeLong (adopt_patterns):** acceptance loss on long inputs comes mainly from **distance** (the needed text is beyond the drafter's effective range), not from length. Holds for EAGLE-3, DFlash and DSpark. It is training-free: the target's attention picks the needed sentences and the drafter reads a 2K working set. Acceptance rises 1.8–2.6×, decode is 1.2–2.3× faster than the original drafters. **GDN-hybrid fit:** only the few full-attention layers give attention scores. Cheap first step: measure DFlash2 acceptance against needle distance.
- **Cadence (worth_investigating):** speculation is a shared cost across the batch. Results: 1.30× over AR, 1.26× over SGL-SD, regression rate 31.4% → 0.53% (Qwen3-32B, 33.8 req/s). It barely matters at our np≤4. "Regression rate" is a useful metric to add to our spec benchmarks.
- **LinearSpec (adopt_patterns, best GDN fit):** the drafter reuses the target's top 3 GDN layers plus its last attention layer, with no draft KV cache and no draft prefill. +17% over DFlash and +9% over DSpark at 128K (Qwen3.5-4B, SGLang, tested up to 9B). It needs a trained drafter and llama.cpp plumbing for read-only shared GDN state. A medium-term successor to DFlash2.
- **PR #33373 (adopt, merged 2026-12-02):** at temp 0, a replay after checkpoint restore now re-accepts the replayed tokens. Before, a near-tie flip could loop restores forever (#23268). Relevant to our checkpointed hybrids: rebase onto it, and suspect it first for any temp-0 spec stall.

## Looped / merging: DLA (3362), PSA (3363) — monitor
- **DLA:** stores the per-token mean across loops plus low-dimensional contrast codes. Resident memory −23.5% vs LLA, +2.29 pts. Requires training; no looped LMs in our lineup.
- **PSA:** merges RLVR experts using a Gram matrix weighted by token-level policy shifts, plus polar alignment. Only relevant if local RLVR (PocketRL) produces multiple experts.

## Wave 2 nominations
1. `github.com/jaz-lang/jaz-evals` (high): rerun the StuLife/AppWorld cost claims in tokens on local models.
2. `llama.cpp` issue #23268 (high): root cause of the temp-0 stall.
3. `llama.cpp` PR #25819 (medium): the alternative fix that detects the loop.
4. PocketRL project page (medium): 27B profiles and ROCm port assessment.
5. rStation ActGRA finding (medium): provenance of the autonomous-research discovery.
6. PocketRL HF models (low).
