# w2e-akita-qwen4-benchmark

## Entry: akita (intake-3611)
Source: https://akitaonrails.com/en/2026/12/04/llm-open-source-benchmark-qwen-4-35b-the-new-champion/ (read in full from $S/src/akita.txt). Full structured result: $S/out/akita.json.

### Claim table
| Claim | Verdict | Evidence |
|---|---|---|
| Setup: llama.cpp 1.1.0-dev, CUDA 13 sm_120, RTX 5090 32 GB, UD-IQ4_NL, -c 131072 q8_0 KV, -np 1, draft-mtp n-max 2, temp 1.0 top-p 0.95 top-k 20 min-p 0 | Confirmed | exact command line in post |
| 5090 decode 198-239, 32k prefill 8,300, cold TTFT 5.1 s; Strix Halo ROCm 44.9-65.2, prefill 974 | Confirmed, narrowed | ranges, no repeat count, single user |
| MTP acceptance 59-78.5%; +40.5% on ROCm | Partial | 5090 MTP-off baseline not given; 62.9 vs 65.2 both appear |
| benchmark-v3 99.9 vs 99.3 / 98.4 / 94.3 (18 tasks, 900 s cap) | Partial | one run per model shown; 0.6 margin not shown significant; hard canary saturated at 100 for all |
| Quirks: reasoning_effort off gives HTTP 500; -np 1 needed; Strix needs -lm dio | Confirmed | stated in post |
| Independent vs vendor | Own measurements; architecture, AA index 25 and DeepSWE chart are restatements | |

### Settled specifics
Models: Qwen4-35B-A3B UD-IQ4_NL (33.1 GB, two shards), also UD-IQ4_XS/IQ3_XXS recommended for 24/16 GB (not measured here; 24 GB "~130+ w/ MTP" and Apple figures in the master table are unsupported by a stated run). Competitors: Qwen3.8 Flash-Next IQ3_S (Basalt), looped Qwen3.8 (Strata), Inkling 2 Mini, Strata v0.2.26 Qwen4. Thinking mode: thinking sampler (temp 1.0), reasoning preserved by the template. Speculative: built-in MTP only; no DFlash2 on llama.cpp. Failure modes: template 500 on bare reasoning_effort off; Qwen4 uses ~2x output tokens on the hard canary (204k vs ~98k); looping and tool-call parse failures are NOT-FOUND-IN-SOURCE (not tested at other temperatures). Quality scoring: 18 tasks, hidden adversarial tests, bubblewrap, zero nudges, 900 s cap, mean of per-task scores; champion = highest v3 mean (99.9 vs 99.3, margin 0.6; 2 subtests missed).

### Relation to the index and to tqLLM/Basalt
intake-2322 is akitaonrails/llm-coding-benchmark (cost audit, n=1 arms); this post's data is in llm-opensource-benchmark (named, not indexed, not fetched). Versus the tqLLM/Basalt dive (d07): tqLLM 3090 greedy thinking-off 175.9 plain / 209.7-265.6 MTP; Basalt 5090 conv 460-510 with DFlash2. The 198-239 here is temp-1.0 thinking, stock llama.cpp, q8_0 KV, MTP n-max 2. Shape only: stock llama.cpp already gets ~200+ on a 5090, and custom Strata was 1.5-2.9x slower. This does not corroborate or refute tqLLM/Basalt numbers (different engines, sampler, GPU).

### Principles and hardware
| Principle | MI210 | Zen 5 |
|---|---|---|
| PLE table on host mmap, trunk in VRAM | works (lane already does, 36-37 GiB resident) | works |
| Built-in MTP n-max 2 | works; lane d2 accept 71.63%, net slower than d0 before Wave 4C (queue L236), faster after (L245) | untested |
| LCP checkpoint prefix cache for hybrid agents | works with fork support | works |
| Single-GPU 5090/Strix throughput | not comparable | not comparable |

### Lane grounding
model-evaluation-queue.md:L233-L249 and L362 @ 5d731fe cover QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 and sync oracle; harness-program.md has no Qwen4-35B entry (grep). The post changes nothing about the slot evaluation except two cheap carry-overs: use the thinking sampler and probe the reasoning_effort off template failure.

### Actionables ledger
1. Task: sampler and reasoning_effort-off probe on synced build (queue, QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1).
2. Knowledge-only: MTP acceptance cross-check (lane 71.63% at d2 vs 59-78.5%).
3. Decline: Strata/custom engine adoption.
4. Caller: locate llm-opensource-benchmark raw data (URL not seen).

Dive-surfaced sources: none with a seen URL.

Adversarial search: not run (WebSearch is a deferred tool and the brief allowed one or two; negative is therefore not claimed); this entry's independent-vs-restatement split comes from the post's own text.

Artifact audit: clean
