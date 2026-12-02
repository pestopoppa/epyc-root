# Sweep 4A deep dive: PARD, Loom Qwen3-0.6B, Inkling-2-Mini pi preview, pi harness

lane_head `6218fc00b7f128f711fd33eed1adbc17f949695a` · 2026-12-02 · targets: MI210 gfx90a (ROCm 6.2) and EPYC 9655. Wave cap 4 close-out.

## intake-3332 PARD / PARD-2: parallel draft models for target-independent speculative decoding (AMD)

https://github.com/AMD-AIG-AIMA/PARD · verdict **worth_investigating** · read_depth FULL · credibility 4

- PARD converts AR draft models into parallel (single-forward multi-token) draft models; COD training cuts draft training cost up to 3x.
- In vLLM PARD reaches up to 3.67x on LLaMA3.1-8B (264.88 tok/s), 1.15x over EAGLE-3 (paper, vLLM v0).
- PARD-2 (dual-mode target-independent/target-dependent) claims up to 6.94x lossless; vs EAGLE-3 1.9x and PARD 1.3x on Llama3.1-8B.
- vLLM v1 table: Qwen3-8B avg 3.99x PARD, 5.45x PARD-2(TD) vs EAGLE3 1.89x, but measured on A100/H20 only, no MI-series numbers.
- Released drafts: PARD-Qwen3-0.6B, PARD-Qwen2.5-0.5B, PARD-Llama-3.2-1B, PARD2-Qwen3-8B/14B, PARD2-Llama-3.1-8B; vLLM and TensorRT-LLM integrated, llama.cpp not mentioned; ROCm only as base docker (rocm6.3.2).

**Notes:** README only (not paper). Canonical repo moved to AMD-AGI/PARD (submitted AMD-AIG-AIMA). Speedups are batch-1-ish decode on NVIDIA; PARD-2 rows lack a version tag (just "vLLM") and PARD-2 6.94x is the best single cell (humaneval), not average (5.13x). ROCm support = a base docker image only; MI210/gfx90a (ROCm 6.2) untested; no benchmark on AMD GPUs. Our stack is llama.cpp-based (custom) so the vLLM integration does not transfer directly; Qwen3-0.6B PARD draft is a cheap candidate for Qwen3 family targets only with acceptance measured first (alpha-before-specdec rule). Mask-token parallel drafting needs target-side verify of k=12 default draft tokens - on CPU Zen5 verify batch cost matters.

**Conclusion:** PARD is a credible target-independent drafter family with released small Qwen3/Llama drafts and vLLM integration, but nothing here shows ROCm/MI210 or llama.cpp support; treat as an acceptance-rate (alpha) measurement candidate, not a ready win.

**Anchors:**
- claim 0 (README Introduction): `PARD improves draft-model training efficiency by up to **3×** while maintaining strong accuracy`
- claim 1 (README Introduction): `When integrated into vLLM, PARD achieves up to **3.67×** speedup on LLaMA3.1-8B, reaching **264.88 tokens/s**, and outperforms EAGLE-3 by **1.15×**.`
- claim 2 (README PARD-2): `PARD-2 achieves up to **6.94× lossless acceleration**. On LLaMA3.1-8B, PARD-2 surpasses EAGLE-3 by **1.9×** and PARD by **1.3×**`
- claim 3 (README vLLM v1 table, Q3 8B rows): `| PARD | Q3 8B | vllm-v0.16.0 | A100 | 386.10 | 5.05 | 336.70 | 4.40 | 192.31 | 2.52 | 305.04 | 3.99 |`
- claim 4 (README Installation / Base Docker): `# rocm rocm/pytorch:rocm6.3.2_ubuntu22.04_py3.10_pytorch_release_2.5.1_preview`
- claim 4 (README Model Weights PARD2): `| llama3 | amd/PARD2-Llama-3.1-8B | [🤗 HuggingFace](https://huggingface.co/amd/PARD2-Llama-3.1-8B ) | | Qwen3 | amd/PARD2-Qwen3-8B |`

## intake-3333 Loom package for Qwen3-0.6B Q4_K_M (AMD hrx-loom, Strix Halo / R9700)

https://huggingface.co/loom-fun/unsloth-Qwen3-0.6B-loom · verdict **not_applicable** · read_depth FULL · credibility 3

- Package targets only gfx1151 (Strix Halo, 216 GB/s) and gfx1201 (R9700, 613 GB/s); no gfx90a/CDNA artifacts, and 16 GB gfx1201 is unmeasured.
- Strix Halo decode 305.9 tok/s vs llama.cpp ROCm 266.4 and Vulkan 313.2 (margin -2% vs best); decode is a tie/loss, prefill is the win.
- Prefill +32% to +49% on Strix Halo and +53% to +66% on R9700; 4-stream aggregate 1770.0 vs 839.3 tok/s (+80%) on R9700.
- Serving is hrx-loom 0.3.0 loom-serve with amdgpu device and completion_spin_ns=4294967295 (busy-wait) over the unmodified Q4_K_M GGUF.
- Comparison caveats: llama.cpp measured 2026-11-13/16, Loom 2026-11-30, different jobs, device not recorded, no spec decoding, ctx 40,960, 4 concurrent.

**Notes:** Model-card self-report; every number is vendor-run on AMD DevLab runners, not independently reproduced. Nothing for MI210 (gfx90a, wave64 CDNA2); artifacts are RDNA3.5/RDNA4-specific generated kernels. Useful as a reference for roofline-percentage reporting and honest tie-margin (+-3%) methodology. The "margin vs best llama.cpp" uses Vulkan too, so decode rows against ROCm alone look better than the headline margin. 0.6B is a draft-size model: relevant only as a possible Qwen3 drafter substrate.

**Conclusion:** Loom Qwen3-0.6B supports Strix Halo (gfx1151) and R9700 (gfx1201) only; it is not usable on MI210 and its gains are prefill/batch, not single-stream decode.

**Anchors:**
- claim 0 (Performance, Strix Halo roofline methodology bullet): `the hardware ceiling for this GGUF on AMD Ryzen AI Max+ 395 "Strix Halo" (gfx1151) at 216 GB/s and 59 TFLOP/s`
- claim 0 (Performance, R9700 roofline bullet): `AMD Radeon gfx1201 16 GB class (RX 9070 XT, RX 9070) (gfx1201, 16 GB): not measured (no runner for this GPU yet).`
- claim 1 (Performance, Strix Halo table): `| decode tok/s, short prompt | 266.4 | 305.9 | -2 % | 552.8 | 55 % | 313.2 |`
- claim 2 (Performance, R9700 table): `| prefill tok/s, 2k document | 26902.1 | 44707.4 | +66 % | 192761.6 | 23 % | 22440.8 |`
- claim 2 (Performance, R9700 table): `| 4 streams, aggregate decode tok/s | 839.3 | 1770.0 | +80 % | 3681.7 | 48 % | 985.5 |`
- claim 3 (Quick start): `loom-serve --model=Qwen3-0.6B '--device=amdgpu://?completion_spin_ns=4294967295' --pool_backing=fixed`
- claim 4 (Performance methodology): `Measured 2026-11-30; device not recorded; hrx-loom `0.3.0` (hrx-system commit unknown)`
- claim 4 (Features): `| context size | ✅ | 40,960 tokens per request | | concurrency | ✅ | 4 concurrent requests |`

## intake-3334 Inkling-2-Mini pi-adapted preview: RL LoRA adapter for the pi agent at reasoning effort none

https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted-preview · verdict **worth_investigating** · read_depth FULL · credibility 3

- AsyncGRPO LoRA (r=32, attention projections, 200 steps, lr 2e-5, 8 rollouts/task, 1,050 Harbor tasks, 2x B300) trained with pi at reasoning effort none.
- Terminal-Bench 2.1 (87 tasks): 54.0% -> 56.3% (+2.3 +-7.8); SWE-bench Pro hard 51: 70.6% -> 74.5% (+3.9 +-10.9); accuracy gains within noise.
- Efficiency gain: 27% (TB2.1) and 39% (SWE-bench Pro) fewer tool calls, 37% and 47% fewer generated tokens on tasks both solve.
- Served via vLLM nightly commit with --enable-lora --max-lora-rank 32 and inkling tool/reasoning parsers; openai-completions API only (not Responses).
- Limitations: trained and evaluated only with pi and effort none; small benchmarks give ~+-8 and +-11 pt intervals.

**Notes:** Preview-grade, single attempt/task, one adapter step. Accuracy not distinguishable from base; efficiency claim is the real signal. The efficiency claim on "tasks both solve" is a conditional subset (selection effect). Requires nightly vLLM + GPU hardware; base Inkling-2-Mini is not in our stack; GGUF companion mentioned. Value to us: recipe evidence that harness-specific RL reduces tool-call count - relevant to agent-harness work, not to local MI210 serving.

**Conclusion:** Training with effort=none on pi yields large efficiency (fewer calls/tokens) gains but statistically indistinguishable accuracy; evidence is thin and harness-specific.

**Anchors:**
- claim 0 (Training): `200 steps at learning rate 2e-5, 8 rollouts per task, on 2× NVIDIA B300.`
- claim 0 (Training): `AsyncGRPO](https://huggingface.co/docs/trl/main/en/async_grpo_trainer) (TRL) with LoRA (r = 32, attention projections), on 1,050 Harbor tasks`
- claim 1 (Results table): `| Terminal-Bench 2.1 (87 tasks) | 54.0% | **56.3%** | +2.3 ± 7.8 | −27% |`
- claim 1 (Results table): `| SWE-bench Pro, hard 51 | 70.6% | **74.5%** | +3.9 ± 10.9 | −39% |`
- claim 2 (Header tip): `27% (Terminal-Bench 2.1) and 39% (SWE-bench Pro) > fewer tool calls than the base model, and 37% and 47% fewer generated tokens.`
- claim 3 (Use with pi): `Serve the adapter with vLLM (Inkling 2 Mini needs a nightly; we used commit `b976fff86af82c559b19aa676f52ea193eb0c188`).`
- claim 4 (Limitations): `Small benchmarks: the 95% intervals on the accuracy differences are about ±8 and ±11 points.`

## intake-1360 (re-encounter; duplicate prevented per SKILL.md §2b) pi: minimal extensible coding-agent harness monorepo (earendil-works)

https://github.com/earendil-works/pi · verdict **worth_investigating** · read_depth PARTIAL · credibility 3

- Pi is a minimal extensible agent harness, customized through extensions, skills, prompt templates, themes and Pi packages; sub-agents and plan mode intentionally omitted.
- Monorepo packages: chord, pi-telemetry, pi-ai (multi-provider LLM API), pi-durable, pi-agent-core (tool calling + state), pi-coding-agent (CLI), pi-tui.
- Run modes: interactive, print/JSON, RPC, TypeScript SDK; requires Node.js 22.19 or newer.
- No built-in permission system; runs with launching user privileges; containerization via Gondolin micro-VM, Docker or OpenShell.
- Supply-chain hardening: exact-pinned deps, min-release-age=2, --ignore-scripts installs, npm audit signatures in CI.

**Notes:** The README does NOT enumerate the built-in tool surface (read/write/edit/bash etc.) - that lives in packages/coding-agent/docs, not fetched; read_depth PARTIAL for the tool-surface question. Architecture is clear: pi-ai provider layer, pi-agent-core runtime, coding-agent CLI. Explicit absence of permissions is a safety consideration for our own harness use; the adapter above was trained for this harness.

**Conclusion:** pi is a deliberately minimal harness with a layered package architecture and no permission system; its exact tool list must be read from the coding-agent docs, which this README does not contain.

**Anchors:**
- claim 0 (README intro): `Pi ships with powerful defaults but skips features like sub-agents and plan mode.`
- claim 1 (README Packages table): `| **[@earendil-works/pi-agent-core](packages/agent)** | Agent runtime with tool calling and state management |`
- claim 2 (README Getting started): `Pi requires Node.js 22.19 or newer. The macOS, Linux, and Windows installers can install it if needed.`
- claim 3 (README Permissions): `Pi does not include a built-in permission system for restricting filesystem, process, network, or credential access.`
- claim 4 (README Supply-chain hardening): ``.npmrc` sets `save-exact=true` and `min-release-age=2` to avoid same-day dependency releases during npm resolution.`

## Derived actionables

- S4A-1 [intake-3332] Measure PARD-Qwen3-0.6B / PARD2-Qwen3-8B acceptance (alpha) against our Qwen3 targets offline on CPU before any GPU or llama.cpp port work → S1/spec-decode lane / candidate_experiment
- S4A-2 [intake-3332] Check vLLM ROCm 6.2/gfx90a feasibility of parallel_draft_model before relying on it → S1/GPU lane / backlog
- S4A-3 [intake-3333] Record Loom as not applicable to gfx90a; keep only the roofline-% and +-3% tie-margin reporting convention as methodology reference → S3/backlog / close_not_applicable
- S4A-4 [intake-3334] Track harness-specific RL adapters as evidence for tool-call-count reduction; do not adopt → S3/backlog / watch
- S4A-5 [intake-1360 (re-encounter; duplicate prevented per SKILL.md §2b)] Read packages/coding-agent/docs for the exact built-in tool list if agent-harness comparison is needed → S3/backlog / deferred_wave_cap_4

## Declined (wave_cap_4)

- https://huggingface.co/amd/PARD-Qwen3-0.6B — Draft size, license and recommended draft_k for Qwen3 targets
- https://docs.vllm.ai/en/latest/features/speculative_decoding/parallel_draft_model/?h=pard#parallel-draft-models — Whether the vLLM path runs on ROCm
- https://arxiv.org/abs/2605.08632 — Methodology behind 6.94x and acceptance numbers
- https://github.com/loom-fun/loom-skills — How Loom programs are generated and whether CDNA targets are planned
- https://github.com/ROCm/hrx-system — Supported gfx targets of hrx-loom
- https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted-preview-GGUF — llama.cpp servability of the adapter
- https://huggingface.co/spaces/trl-lib/trl-recipes/tree/main/recipes/harness-adapters/Inkling-2-Mini — Exact RL recipe and reward
