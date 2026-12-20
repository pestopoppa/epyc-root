# Research Intake Deep Dives — 2026-12-20 (`intake-20261220-dec20`)

- **KB Range:** `intake-4342`..`intake-4388` (`47` new entries) + mandatory full re-read updates to `intake-1107` (`d10`) and `intake-1110` (`d12`)
- **Policy Verification:** `stage2-quality/v1` `WARN_WITH_WAIVER exit=0` (`report_sha256=bfdbd9979b67cdb6`, `0` unwaived findings across `49` entries, `19` workers, Waves 0–1, `1` cryptographic `approved_narrow_partial` waiver for quarantined inline `d18`); claim-grouped SC76 `0 not_entailed` across `335` anchored claim groups (`46` overrides applied in `sc76_overrides.json`).
- **Stage-3 Plan:** [`stage3-plan.md`](stage3-plan.md)

| Run ID | KB ID | Wave | Worker | Disposition | Title |
|---|---|---|---|---|---|
| `d01` | `intake-4342` | 0 | `w1.md` | `monitor` | Strata muse-glimmer15-sm86 CUDA 13 sm_86 engine |
| `d02` | `intake-4343` | 0 | `w1.md` | `monitor` | Muse-Glimmer-1.5-30B-Uncensored-Strata HF model card |
| `d03` | `intake-4344` | 0 | `w2.md` | `integrated` | Get the model |
| `d04` | `intake-4345` | 0 | `w2.md` | `integrated` | Run inference |
| `d05` | `intake-4346` | 0 | `w2.md` | `integrated` | Muse Glimmer 1.5 Model Card |
| `d06` | `intake-4347` | 0 | `w1.md` | `monitor` | Meta muse-inference repo |
| `d07` | `intake-4348` | 0 | `w3.md` | `integrated` | Muse Glimmer text architecture, gated attention and multimodal DFlash integration |
| `d08` | `intake-4349` | 0 | `w3.md` | `integrated` | Muse Glimmer 1.5 vision/video projector and converter |
| `d09` | `intake-4350` | 0 | `w6.md` | `integrated` | Why we finetuned a 4B model to code invoices |
| `d10` | `intake-1107` | 0 | `w5.md` | `monitor` | Towards a Science of Scaling Agent Systems |
| `d11` | `intake-4351` | 0 | `w6.md` | `integrated` | Understanding Agent Scaling in LLM-Based Multi-Agent Systems via Diversity |
| `d12` | `intake-1110` | 0 | `w5.md` | `integrated` | Why Do Multi-Agent LLM Systems Fail? (MAST) |
| `d13` | `intake-4352` | 0 | `w7.md` | `monitor` | Rattle: verified systems-language research preview |
| `d14` | `intake-4353` | 0 | `w7.md` | `monitor` | Rattle community guide: caveats and trust boundary |
| `d15` | `intake-4354` | 0 | `w4.md` | `integrated` | davetha/llama.cpp-mi210 gfx90a KV/TurboQuant/KIVI fork |
| `d16` | `intake-4355` | 0 | `w4.md` | `integrated` | davetha/mi210-llm-stack 2x MI210 optimization journal |
| `d17` | `intake-4356` | 0 | `w3.md` | `monitor` | Consolidating Specialized Drafters for Multi-Domain Speculative Decoding |
| `d18` | `intake-4357` | 0 | `w7.md` | `monitor` | INLINE-1: Buzz orchestration hypotheses under quarantine |
| `e02` | `intake-4358` | 1 | `w1a.md` | `integrated` | Strata Glimmer runner: resident prefix reuse and optional residual projection |
| `e03` | `intake-4359` | 1 | `w1b.md` | `monitor` | Muse-Glimmer-1.5-30B-INT4 official packed target |
| `e04` | `intake-4360` | 1 | `w1b.md` | `monitor` | Muse-Glimmer-1.5-30B-INT4-assistant official DFlash-2 drafter |
| `e05` | `intake-4361` | 1 | `w1c.md` | `monitor` | Muse Glimmer 1.5 30B — ExecuTorch checkpoints |
| `e06` | `intake-4362` | 1 | `w1c.md` | `monitor` | AMD GPUs (ROCm) |
| `e07` | `intake-4363` | 1 | `w1c.md` | `monitor` | Releases · meta-models/muse-inference |
| `e08` | `intake-4364` | 1 | `w1d.md` | `integrated` | Muse serving defaults and reproducibility |
| `e09` | `intake-4365` | 1 | `w1a.md` | `monitor` | Strata Glimmer engine directory and retained build/runner code |
| `e10` | `intake-4366` | 1 | `w1a.md` | `integrated` | ExecuTorch Muse Glimmer: off-graph batching, quantization numerics and Native PTN |
| `e11` | `intake-4367` | 1 | `w1b.md` | `monitor` | Muse-Glimmer-1.5-30B BF16 reference and GETTING_STARTED |
| `e13` | `intake-4368` | 1 | `w1d.md` | `integrated` | Corrected DFlash loading diagnosis: exhausted device memory |
| `e14` | `intake-4369` | 1 | `w1d.md` | `integrated` | Muse ATEM end-of-message and trailing tool calls |
| `e15` | `intake-4370` | 1 | `w1e.md` | `integrated` | Misc. bug: mtmd can skip the last video frame in Muse-Glimmer 1.5 · Issue #35168 · ggml-or |
| `e16` | `intake-4371` | 1 | `w1e.md` | `integrated` | mtmd : fix Muse Glimmer video frame sampling to match Transformers by Vect0rM · Pull Reque |
| `e17` | `intake-4372` | 1 | `w1f.md` | `integrated` | davetha/llama.cpp-mi210 patch 03: TurboQuant wave64 ballot/shfl fixes |
| `e18` | `intake-4373` | 1 | `w1f.md` | `integrated` | davetha/llama.cpp-mi210 patch 06: CDNA MMQ tile retune + stream_k=false |
| `e19` | `intake-4374` | 1 | `w1f.md` | `integrated` | davetha/llama.cpp-mi210 patch 14: route IQ4_NL to MMQ on CDNA2 |
| `e20` | `intake-4375` | 1 | `w1g.md` | `monitor` | llama.cpp-mi210 patch 12: pin host state buffer during sequence-state restore (ROCm multi- |
| `e21` | `intake-4376` | 1 | `w1g.md` | `monitor` | llama.cpp-mi210 patch 01: per-layer (per-device) KV cache types |
| `e22` | `intake-4377` | 1 | `w1g.md` | `declined` | llama.cpp-mi210 tools/rejected: five measured-negative gfx90a kernel experiments |
| `e23` | `intake-4378` | 1 | `w1h.md` | `integrated` | KV Cache Compression: What Actually Works on gfx90a (davetha/mi210-llm-stack docs/54) |
| `e24` | `intake-4379` | 1 | `w1h.md` | `integrated` | davetha/mi210-llm-stack benchmarks/ledger.jsonl (MI210 tried-lead ledger) |
| `e25` | `intake-4380` | 1 | `w1i.md` | `monitor` | ybkim95/agent-scaling — code for 'Capable language models can outgrow the benefits of coll |
| `e26` | `intake-4381` | 1 | `w1i.md` | `integrated` | SafeRL-Lab/Agent-Scaling — code for 'Understanding Agent Scaling in LLM-Based Multi-Agent  |
| `e27` | `intake-4382` | 1 | `w1j.md` | `monitor` | Rattle |
| `e28` | `intake-4383` | 1 | `w1j.md` | `monitor` | AnTT |
| `e29` | `intake-4384` | 1 | `w1k.md` | `monitor` | x86-model |
| `e30` | `intake-4385` | 1 | `w1j.md` | `declined` | Threat model |
| `e32` | `intake-4386` | 1 | `w1k.md` | `monitor` | What a system must match |
| `e33` | `intake-4387` | 1 | `w1l.md` | `monitor` | Rattle x86: What the model claims |
| `e34` | `intake-4388` | 1 | `w1k.md` | `monitor` | A Verified zlib in Rattle |
