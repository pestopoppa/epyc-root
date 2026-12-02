# Sweep 3A — Speculative Actions, PARD, Loom workflows (2026-12-02)

lane_head: 6218fc00b7f128f711fd33eed1adbc17f949695a

## intake-3326 — Speculative Actions: A Lossless Framework for Faster Agentic Systems
- source: https://arxiv.org/abs/2510.04371 (paper), expanded from intake-3321
- verdict: **worth_investigating** | relevance medium | novelty medium | credibility 3 | read FULL

**Key claims (anchored):**
- Speculative actions: a fast Speculator predicts the agent's next environment action while the slow authoritative Actor executes; speculation commits only on a match. Reports up to 55% next-action prediction accuracy and up to 20% latency reduction.
  - [Abstract] "we achieve up to 55% next-action prediction accuracy, translating into up to 20% latency reductions."
- Chess: with 3 speculative predictions, average time saving was 19.5% at 54.7% average prediction accuracy over 5 runs.
  - [§3.1.2 Results] "Across 5 runs, using 3 predictions yields an average time saving of 19.5 % 19.5\% with an average prediction accuracy of 54.7"
- HotpotQA: the Speculator predicts the ground-truth API call up to 46% of the time with top-3 prediction.
  - [§3.3 / App. B.2.2] "predicts ground truth API call up to 46 % 46\% of the time with top-3 prediction"
- Losslessness rests on semantic guards, safety envelopes (idempotent/reversible/sandboxed side effects) and repair paths; irreversible effects (deleting records, placing orders) make naive speculation unsafe.
  - [§1 / §2 Side effects and safety] "(a) semantic guards (actors confirm equivalence of state transitions before commit), (b) safety envelopes (only idempotent, reversible, or sandboxed speculative side effects), and (c) repair paths"
- Lossy OS-tuning extension: joint Speculator+Actor reaches the optimal setting (0.2 ms min_granularity) in 10-15 s versus about 200 s for Actor-only.
  - [§4.2 Results] "reaches the optimal setting (0.2 ms min_granularity ) in 10-15 s, whereas Actor-only requires ∼ \sim 200 s"

**Reported results:** Up to 55% next-action accuracy, up to 20% latency reduction (chess 19.5% @54.7%, 3 preds); HotpotQA top-3 up to 46%; OS tuning converges 10-15 s vs ~200 s. Gains modest and single-step; accuracy ceilings are mid-range.

**Notes:** No mention of Swan or SPORK in the fetched text (0 hits) - the comparison is by concept only: Swan/SPORK-style spec-decoding is token-level over one model; Speculative Actions is agent-step-level over tool calls/MCP. Orthogonal, not a competitor. Relevant to orchestrator MCP/REPL on EPYC: only safe for idempotent/read-only tools (eligibility checks, prefetch retrieval); no code/GPU kernel involvement. Self-hosted LLM concurrent calls assumed cheap due to continuous batching - not true on a single MI210 saturated by queue.

**Corrections:** Abstract says "lossless" but §4 OS tuning is explicitly lossy; only chess/e-commerce/HotpotQA are lossless. "up to 20%" is a best-case latency win from 3-wide speculation (extra calls, extra cost) not a typical figure.

**Reader should conclude:** A reasonable, small-win pattern for hiding tool latency in the orchestrator by speculating idempotent next calls; token-level specdec stays the main lever. Do not expect >20% and gate behind a read-only-tool allowlist.

## intake-3327 — PARD: Accelerating LLM Inference with Low-Cost PARallel Draft Model Adaptation
- source: https://arxiv.org/abs/2504.18583 (paper), expanded from intake-3321
- verdict: **worth_investigating** | relevance high | novelty medium | credibility 3 | read FULL

**Key claims (anchored):**
- PARD (AMD): target-independent parallel draft model; up to 3.67x speedup on LLaMA3.1-8B at 264.88 tokens per second, 1.15x faster than EAGLE-3 (vLLM).
  - [Abstract] "On the vLLM inference framework, PARD achieves up to 3.67 × \times speedup on LLaMA3.1-8B, reaching 264.88 tokens per second, which is 1.15 × \times faster than EAGLE-3"
- Headline throughput was measured on an A100-40GB GPU: 264.88 tokens per second, 1.72x vanilla SD.
  - [§1 contributions] "reaching a state-of-the-art throughput of 264.88 tokens per second on an A100-40GB GPU, which is 1.72 × \times faster than vanilla SD"
- Conditional Drop-token (COD) training improves draft adaptation training efficiency by 3x versus traditional masked-prediction training.
  - [Abstract] "COD method improves draft model training efficiency by 3 × \times compared with traditional masked prediction training"
- Draft adaptation was trained on 8xMI250X with TRL for 4 epochs, i.e. on CDNA-class hardware like our target GPU.
  - [§4.1 Experimental Setup] "We conduct training on 8xMI250X cards using the TRL framework for a total of 4 epochs."
- On code tasks PARD speedups range 3.20x-4.44x, average 2.65x-3.71x across targets.
  - [§4.2 Results] "On code tasks, PARD achieves speedups ranging from 3.20 × \times to 4.44 × \times , with average speedups between 2.65 × \times and 3.71"

**Reported results:** LLaMA3.1-8B on vLLM/A100-40GB: 3.67x, 264.88 tok/s, 1.15x vs EAGLE-3, 1.72x vs vanilla SD; code tasks 3.20-4.44x; batch 1-16 shifts to compute-bound with reduced gains; Transformers-library speedups differ from vLLM.

**Notes:** AMD-authored, trained on MI250X (same CDNA2 family as MI210) but all inference numbers are A100/vLLM; nothing on ROCm/llama.cpp. Target-independence matches our one-drafter-per-family 27B/dflash lines; compare against dflash/MTP acceptance (alpha) before investing. Per memory: measure alpha before specdec investment. Code at github.com/AMD-AIG-AIMA/PARD (observed in text).

**Corrections:** Speedups are vs HF/vLLM AR baselines on A100 with batch 1; not comparable to our llama.cpp-derived serving numbers.

**Reader should conclude:** Cheap, family-wide parallel draft adaptation is plausible on CDNA2 for training, but serving gains on MI210 are unmeasured and must be measured at our shape (np/ctx/batch) before any adoption.

## intake-3328 — Loom: Fetch and serve a model
- source: https://rocm.github.io/hrx-system/loom/serving/workflows/fetch-and-serve/ (blog), expanded from intake-3311
- verdict: **worth_investigating** | relevance medium | novelty medium | credibility 3 | read FULL

**Key claims (anchored):**
- Quickstart: loom-fetch installs a model preset, loom-serve --device=amdgpu serves it (example uses 4 workers).
  - [Quickstart] "loom-fetch --model = moonshine-ai/moonshine-streaming-tiny --preset = streaming --output = ./moonshine loom-serve --device = amdgpu --workers = 4"
- Fetch verifies local weights against the size and SHA-256 recorded in the publisher's lock.
  - [Use a GGUF you already have] "Fetch verifies the local file against the size and SHA-256 in the publisher's lock and downloads the programs and tokenizer."
- Fetch pins a repository to one commit before reading cards/locks/programs, so a moving branch cannot mix revisions.
  - [Fetch a published repository] "Fetch pins the repository to one commit before reading relative cards, locks, and programs. A branch advancing during acquisition cannot mix revisions."
- The reference chat example is a Qwen3-0.6B Q4_K_M GGUF, a demo-scale model.
  - [Use a GGUF you already have] "The Qwen3 card above uses Qwen3-0.6B-Q4_K_M.gguf from its checkpoint origin."
- The walkthrough model uses Loom's AMD GPU implementation and requires a supported AMD GPU; no device/arch list is given on this page.
  - [Fetch a published repository] "It uses the original checkpoint and the Loom library's AMD GPU implementation. A supported AMD GPU is required to serve it."

**Reported results:** No performance numbers; functional walkthrough only (Moonshine Streaming Tiny, Qwen3-0.6B Q4_K_M, tiny-text).

**Notes:** Docs describe a serving path with reproducible fetch; demonstrated models are tiny. No mention of gfx90a/MI210 on this page, so MI210 support is unknown here (see intake-3285 clone evidence listing gfx90a). Not a replacement for llama.cpp serving of 27B-class models.

**Corrections:** Quickstart is for tiny models; do not infer large-LLM serving capability.

**Reader should conclude:** Loom serving is real and documented but only demo-scale; worth one cheap smoke on MI210, not a stack candidate.

## intake-3329 — Loom: Acquiring Loom
- source: https://rocm.github.io/hrx-system/loom/getting-started/acquiring-loom/ (blog), expanded from intake-3311
- verdict: **worth_investigating** | relevance medium | novelty low | credibility 3 | read FULL

**Key claims (anchored):**
- Requires Python 3.12+ and, on Linux x86-64, glibc 2.39+ with GLIBCXX_3.4.31.
  - [Platform requirements] "Use Python 3.12 or newer and one of these platforms: Platform Required system runtime Linux x86-64 glibc 2.39 or newer and libstdc++ providing GLIBCXX_3.4.31"
- AMD GPU execution uses libamdf with the OS driver; a ROCm SDK installation is not required.
  - [Platform requirements] "AMD GPU and NPU execution uses libamdf with the operating system's device driver. The account running Loom needs permission to access the device. The SDK includes its native libraries and C++ importer support; a ROCm SDK installation is not required."
- pip install 'hrx-loom[hf]' provides compiler, runtime, Python APIs and loom-fetch/loom-serve/loom-benchmark.
  - [Install] "The hrx-loom Python wheel installs the Loom compiler, runtime, Python APIs, and command-line tools, including loom-fetch , loom-serve , and loom-benchmark ."
- Development wheels are pre-release: hrx_loom-0.2.0.dev0 (manylinux_2_39_x86_64) from CI artifacts.
  - [Install in a virtual environment] "the Linux development release profile uses: python -m pip install './hrx_loom-0.2.0.dev0-py3-none-manylinux_2_39_x86_64.whl"
- Vulkan fallback needs a Vulkan 1.3 device with buffer device address support.
  - [Platform requirements] "requires a Vulkan 1.3 device with buffer device address support"

**Reported results:** No numbers. Install requirements: Python 3.12+, glibc 2.39+, no ROCm SDK needed.

**Notes:** Install is a pip wheel into a venv, status: 0.2.0.dev0 development builds. ROCm 6.2 status: the page says no ROCm SDK is required (uses libamdf + OS driver), so the host ROCm 6.2 is not a stated constraint either way; gfx90a support is not stated here. Needs glibc 2.39 (Ubuntu 24.04-class); verify host OS before install.

**Reader should conclude:** Installation is low-friction (pip, no ROCm SDK) but gated by glibc 2.39 and unverified gfx90a support; check with ldd --version and loom-run --list_drivers.

## Derived actionables
- S3A-1 (intake-3326) [box→S3/orchestrator]: Add a read-only-tool allowlist and prefetch-speculation experiment spec for orchestrator MCP/REPL calls (top-3 branches, commit-on-match) — Up to 20% latency saving but only safe for idempotent calls; needs cost accounting on the shared MI210
- S3A-2 (intake-3327) [box→S1/specdec]: Measure PARD-adapted draft vs current dflash/MTP acceptance (alpha) on MI210 at our np/ctx before any adoption — Gains reported only on A100/vLLM; training was on MI250X so adaptation is feasible
- S3A-3 (intake-3329) [box→S1/AKX]: Check host glibc >= 2.39 and run loom-run --list_drivers in an isolated venv to learn whether gfx90a/amdgpu driver is usable — Resolves unstated gfx90a status cheaply; no ROCm SDK dependency
- S3A-4 (intake-3328) [hold→S1/AKX]: Optional smoke: loom-fetch + loom-serve tiny-text on amdgpu, only after GPU queue is empty — Demo-scale models only; do not touch queue

## Dive-surfaced sources
- https://github.com/AMD-AIG-AIMA/PARD — PARD code repository (fetch)
- https://huggingface.co/loom-fun/unsloth-Qwen3-0.6B-loom — Loom Qwen3-0.6B card (fetch)

## Cross-cutting
Speculative Actions vs Swan/SPORK: no Swan/SPORK text in the source; they are orthogonal (agent-step vs token-level). Loom: pip wheel, no ROCm SDK needed, gfx90a/ROCm 6.2 status unstated on both pages.
