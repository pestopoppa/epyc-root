<!-- BEGIN BATCH 2026-11-30-xdistilled -->
# Research Intake Deep-Dive Catalog — 2026-11-30 X-Distilled Rebuilt Batch

- **Date:** 2026-11-30 (post-`epyc-root` `a62196d4b`)
- **New Staged Entries:** **47** (`intake-3182` .. `intake-3228`): **41** external `dive-verified` + **6** quarantined inline `stage1-unverified` (`url: inline:<slug>`)
- **Verified Machine Anchors:** **245 / 245** on new entries + **7 / 7** on explicit `intake-3058` locator fix (`0` errors, `0` cross-paste collisions, `0` dedup collisions, `0` PII bare 12–19 digit hits)
- **Existing Entries Updated:** **25** distinct existing IDs (31 sweep update records), including **1 explicit locator fix** (`intake-3058` → `https://github.com/alesha-pro/llm.asm/tree/main/04-ring1-kernel-surgeon`)
- **Stage 2 Sweeps Executed:** 4 of 4 (Wave Cap 4 closed cleanly; 11 parallel specialist subagents across Sweeps 1–4)
- **Reset Directive Compliance:** `vidya-belief-quarantine` enforced (`0` belief tags, `0` `VB-*` tasks, `cite-check` skipped); dual-hardware evaluated (`MI210 gfx90a` + `EPYC 9655 Zen 5 E22`).

## Deep-Dive Files (11 Audits)

| File | Sweep / Cluster | Size | Scope |
|---|---|---:|---|
| `gguf-supply-chain-malspark-radar-heretic.md` | Sweep 1 (X1) | 49,974 B | GGUF Supply-Chain Attacks (MalSpark), `gguf-radar` Code Audit & Live Active-Download Scans, Heretic Issue #601 Archival |
| `petri-v2-sabotage-ebpf-ring1-audit.md` | Sweep 1 (X2) | 49,219 B | Anthropic Petri 2.0, Xinya Sabotage Thread Reconciliation, `05-ebpf-jev` Hot-Swap/Egress Arena & `intake-3058` Ring -1 Locator Fix |
| `obsidian-ecosystem-and-compiled-wiki.md` | Sweep 1 (X3) | 41,723 B | Obsidian Knowledge Ecosystem, JSON Canvas 1.0 Conformance (`canvas_export.py`), SkillBank Provenance/Rollback & Non-Vidya Wiki Lint |
| `vulkan-tf-inkling-loopedqwen-reconcile.md` | Sweep 1 (X4) | 53,145 B | Quarantined `vulkan_tf` / `loopedqwen` Thread Reconciliations, Live Repo Drift Audit & Inkling-2-Mini / `maya-ik2` Dual-HW Analysis |
| `sweep2a-tfq-bonsai-loopcd-mlxstream.md` | Sweep 2 (2A) | 62,366 B | 1.76-Bit Looped Bonsai 2.5 (Hadamard MTP Fix), `ashhart/TFQ` (`TFQ5`), `mlx-stream` (`DS41`), `mlx-serve#1348` (`LoopCD`), Maya `#1095`, TensorFold `#5684` |
| `sweep2b-inspect-petri-eval-awareness-variance.md` | Sweep 2 (2B) | 53,600 B | `meridianlabs-ai/inspect_petri` v3.1.1 Local Wiring, Souly et al. (`2604.00788v1`), Petri v1, UK AISI, Epoch AI & OpenRouter Exacto |
| `sweep2c-pillar-lophius-evilmodel-malspark.md` | Sweep 2 (2C) | 51,322 B | Pillar Poisoned Templates, `p-e-w/lophius` Clean-Room Patterns, `EvilModel` (`2107.08590v4`) Boundary & MIT `Malspark` (`directed_text` / `special_tokens`) |
| `sweep3a-inkling2-gguf-maya-amd-sushi-exl3.md` | Sweep 3 (3A) | 53,803 B | Upstream `llama.cpp#32187` Inkling-2 Trap, Maya `#1108` `gfx90a` Boundary, `ddalcu/sushi` `Exl3GemmParity` & Eliseev/Mazur (`2312.17238v1`) |
| `sweep3b-k2verifier-difr-judge-stats-eval-awareness.md` | Sweep 3 (3B) | 65,646 B | `K2-Vendor-Verifier`, `DiFR` (`2511.20621v1`), Lee et al. Judge Debiasing (`2511.21140v4`, Live `EV-13b` Breakthrough) & Needham et al. (`2505.23836v3`) |
| `sweep3c-unsloth-mcp-jinja-ssti-rces.md` | Sweep 3 (3C) | 42,204 B | Unsloth `CVE-2026-93348`, MCP Inspector `CVE-2026-119025` + Local `:8000`/`:8100`/MCP Audit & `llama-cpp-python` Jinja2 SSTI `CVE-2024-34359` (Rule 9) |
| `sweep4-noisy-judge-sushi3bpw-inkling2-pr32217.md` | Sweep 4 (Finale) | 40,559 B | Chen et al. `EIF`/`PPI++` (`2601.05420v1`, Dual-Regime `EV-13b` Audit), `Qwen3.8-Flash-Next-Sushi-3bpw` Single-MI210 Pack & Merged `llama.cpp#32217` |

## Complete Staged Entry Index (`intake-3182` .. `intake-3228`)

| ID | Temp ID | Verification | Verdict | Anchors | Source / Locator |
|---|---|---|---|---:|---|
| `intake-3182` | `X1-01` | `dive-verified` | `adopt_patterns` | 6 | GGUF LLM Models with Hidden Malware on Hugging Face Reached 2400+ Victims (MalSpark) (`https://malspark.com/blog/malicious-gguf-models-hugging-face/`) |
| `intake-3183` | `X1-02` | `dive-verified` | `adopt_patterns` | 8 | Root0ne/gguf-radar (v0.1.4 @ 9145f17): Zero-execution GGUF malware scanner, CDR sanitizer, a... (`https://github.com/Root0ne/gguf-radar`) |
| `intake-3184` | `X1-03` | `dive-verified` | `worth_investigating` | 6 | p-e-w/heretic Issue #601 ("Farewell"): Permanent archival of Heretic at v2.1.0 with no desig... (`https://github.com/p-e-w/heretic/issues/601`) |
| `intake-3185` | `X2-01` | `dive-verified` | `adopt_patterns` | 7 | Petri 2.0: New Scenarios, New Model Comparisons, and Improved Eval-Awareness Mitigations (`https://alignment.anthropic.com/2026/petri-v2/`) |
| `intake-3186` | `X2-02` | `stage1-unverified` | `worth_investigating` | 0 | 05-ebpf-jev X Thread Claims: Live KVM Timings, Teacher-in-the-Loop Retrain Concept, and 4-Ag... (`inline:operator-paste-2026-11-30-superalesha-ebpf-jev-posts`) |
| `intake-3187` | `X2-03` | `stage1-unverified` | `worth_investigating` | 0 | Ring -1 Kernel Surgeon X Thread & @codeprabhat ARM64/Metal Single-Token Prefill Critique (Op... (`inline:operator-paste-2026-11-30-superalesha-ring1-thread`) |
| `intake-3188` | `X2-04` | `stage1-unverified` | `worth_investigating` | 0 | Claude Code Kernel Sandbagging Thread Follow-Ups: @edwinarbus Ceiling Replication Contrast &... (`inline:operator-paste-2026-11-30-xinya16-sabotage-thread`) |
| `intake-3189` | `X3-01` | `stage1-unverified` | `worth_investigating` | 0 | rvaniaaaa Inline Distillation: 'The Second Brain Is Not a Storage System. It's a Compiler.' ... (`inline:operator-paste-2026-11-30-rvaniaaaa-second-brain-compiler`) |
| `intake-3190` | `X3-02` | `dive-verified` | `worth_investigating` | 5 | kepano/kepano-obsidian: Bottom-Up Obsidian Vault Template with Typed Properties & Declarativ... (`https://github.com/kepano/kepano-obsidian`) |
| `intake-3191` | `X3-03` | `dive-verified` | `adopt_patterns` | 5 | obsidianmd/jsoncanvas: JSON Canvas 1.0 Open Specification for Infinite Canvas Data (`https://github.com/obsidianmd/jsoncanvas`) |
| `intake-3192` | `X3-04` | `dive-verified` | `worth_investigating` | 2 | kepano/40-questions: Annual and Decade Personal Reflection Questionnaires (`https://github.com/kepano/40-questions`) |
| `intake-3193` | `X3-05` | `dive-verified` | `worth_investigating` | 5 | obsidianmd/obsidian-releases: Signed Desktop Release Manifest & Community Plugin/Theme Registry (`https://github.com/obsidianmd/obsidian-releases`) |
| `intake-3194` | `X3-06` | `dive-verified` | `worth_investigating` | 3 | obsidianmd/obsidian-sample-plugin: Official TypeScript/esbuild Obsidian Plugin Scaffold & Of... (`https://github.com/obsidianmd/obsidian-sample-plugin`) |
| `intake-3195` | `X3-07` | `dive-verified` | `not_applicable` | 3 | kepano/obsidian-minimal: Minimal CSS UI Theme for Obsidian (`https://github.com/kepano/obsidian-minimal`) |
| `intake-3196` | `X3-08` | `dive-verified` | `not_applicable` | 2 | kepano/flexoki: Inky Analog-Paper Color Scheme Palette for Prose & Code (`https://github.com/kepano/flexoki`) |
| `intake-3197` | `X4-01` | `stage1-unverified` | `worth_investigating` | 0 | vulkan_tf Thread-Only Claims & Replies (Ash Hart / @ashxhart): Zig vs Rust/C++, B=1 DSpark v... (`inline:operator-paste-2026-11-30-ashxhart-vulkan-tf`) |
| `intake-3198` | `X4-02` | `stage1-unverified` | `worth_investigating` | 0 | Looped Qwen3.8-27B Thread-Only Remarks (Jason Titus / @jasontitus & @NFT_Chen): v4 GPQA Reco... (`inline:operator-paste-2026-11-30-jasontitus-loopedqwen-thread`) |
| `intake-3199` | `S2A-01` | `dive-verified` | `adopt_patterns` | 6 | Looping 1.76-Bit Ternary Bonsai 2.5 on a 24 GB Mac: Hadamard-MTP Boundary Fix, Bit-Width vs.... (`https://blog.tiltastech.com/projects/looped-bonsai-25-ternary-apple-silicon/`) |
| `intake-3200` | `S2A-02` | `dive-verified` | `worth_investigating` | 7 | ashhart/TFQ (@f211ca515f, v4.1.1): TFQ5 Weyl Golden-Angle 16-Bit Gaussian Trellis (1.5-5.0 b... (`https://github.com/ashhart/TFQ`) |
| `intake-3201` | `S2A-03` | `dive-verified` | `adopt_patterns` | 7 | jasontitus/mlx-stream (@db5a288b9f): DeepSeek-V4.1-Flash (deepseek_v41) Arch Plugin, EXL3 3.... (`https://github.com/jasontitus/mlx-stream`) |
| `intake-3202` | `S2A-04` | `dive-verified` | `adopt_patterns` | 5 | ddalcu/mlx-serve PR #1348 (merged dac98d8): Production LoopCD Contrastive Decoding (Hidden, ... (`https://github.com/ddalcu/mlx-serve/pull/1348`) |
| `intake-3203` | `S2A-05` | `dive-verified` | `adopt_patterns` | 6 | mw00/project-maya PR #1095 (merged locally into v1.1.72, tracked to v1.1.84/v1.1.86): Upstre... (`https://github.com/mw00/project-maya/pull/1095`) |
| `intake-3204` | `S2A-06` | `dive-verified` | `adopt_patterns` | 8 | ashhart/TensorFold PR #5684 (@c73a380, open): Bit-Exact Last-Block Split-K Reduce, Single-La... (`https://github.com/ashhart/TensorFold/pull/5684`) |
| `intake-3205` | `S2B-01` | `dive-verified` | `adopt_patterns` | 7 | meridianlabs-ai/inspect_petri: Inspect-AI Automated Behavioral Auditing Framework (Petri v3.... (`https://github.com/meridianlabs-ai/inspect_petri`) |
| `intake-3206` | `S2B-02` | `dive-verified` | `adopt_patterns` | 7 | UK AISI Alignment Evaluation Case-Study (`https://arxiv.org/abs/2604.00788v1`) |
| `intake-3207` | `S2B-03` | `dive-verified` | `adopt_patterns` | 7 | Petri: An open-source auditing tool to accelerate AI safety research (`https://alignment.anthropic.com/2025/petri/`) |
| `intake-3208` | `S2B-04` | `dive-verified` | `worth_investigating` | 5 | Investigating models for misalignment (UK AI Security Institute Red Team Blog) (`https://www.aisi.gov.uk/blog/investigating-models-for-misalignment`) |
| `intake-3209` | `S2B-05` | `dive-verified` | `adopt_patterns` | 6 | Why benchmarking is hard (`https://epochai.substack.com/p/why-benchmarking-is-hard`) |
| `intake-3210` | `S2B-06` | `dive-verified` | `adopt_patterns` | 5 | Provider Variance: Introducing Exacto (`https://openrouter.ai/blog/announcements/provider-variance-introducing-exacto/`) |
| `intake-3211` | `S2C-01` | `dive-verified` | `adopt_patterns` | 6 | LLM Backdoors at the Inference Level: The Threat of Poisoned Templates (Pillar Security) (`https://www.pillar.security/blog/llm-backdoors-at-the-inference-level-the-threat-of-poisoned-templates`) |
| `intake-3212` | `S2C-02` | `dive-verified` | `adopt_patterns` | 7 | p-e-w/lophius (v1.0.0 @ 7648aa4): Notebook workbench for cross-architecture LLM internals, l... (`https://github.com/p-e-w/lophius`) |
| `intake-3213` | `S2C-03` | `dive-verified` | `worth_investigating` | 6 | EvilModel: Hiding Malware Inside of Neural Network Models (`https://arxiv.org/abs/2107.08590v4`) |
| `intake-3214` | `S2C-04` | `dive-verified` | `adopt_patterns` | 7 | Root0ne/Malspark (v1.0.0 @ 0bdea07): MIT multi-agent malware analysis platform with sealed e... (`https://github.com/Root0ne/Malspark`) |
| `intake-3215` | `S3A-01` | `dive-verified` | `adopt_patterns` | 7 | ggml-org/llama.cpp PR #32187 (Closed, Unsloth): Inkling-2-Small GGUF Schema, SWA-Wrap KV Cel... (`https://github.com/ggml-org/llama.cpp/pull/32187`) |
| `intake-3216` | `S3A-02` | `dive-verified` | `adopt_patterns` | 7 | mw00/project-maya PR #1108 & Mainline ik2_rdna.inc (@38f1b77fdf): AMD HIP Inkling-2-Small En... (`https://github.com/mw00/project-maya/pull/1108`) |
| `intake-3217` | `S3A-03` | `dive-verified` | `adopt_patterns` | 7 | ddalcu/sushi (@3da92c70bc, v1.0.5, MIT): Multi-Rate EXL3 (n=32..64, mul1/mcg, w8..w16), Summ... (`https://github.com/ddalcu/sushi`) |
| `intake-3218` | `S3A-04` | `dive-verified` | `worth_investigating` | 6 | Fast Inference of Mixture-of-Experts Language Models with Offloading (Eliseev & Mazur, 2023) (`https://arxiv.org/abs/2312.17238v1`) |
| `intake-3219` | `S3B-01` | `dive-verified` | `adopt_patterns` | 6 | MoonshotAI/K2-Vendor-Verifier: Open-Source Tool-Calling & Serving-Fidelity Verifier for Kimi... (`https://github.com/MoonshotAI/K2-Vendor-Verifier`) |
| `intake-3220` | `S3B-02` | `dive-verified` | `adopt_patterns` | 6 | DiFR: Inference Verification Despite Nondeterminism (`https://arxiv.org/abs/2511.20621v1`) |
| `intake-3221` | `S3B-03` | `dive-verified` | `adopt_patterns` | 6 | How to Correctly Report LLM-as-a-Judge Evaluations (`https://arxiv.org/abs/2511.21140v4`) |
| `intake-3222` | `S3B-04` | `dive-verified` | `adopt_patterns` | 6 | Large Language Models Often Know When They Are Being Evaluated (`https://arxiv.org/abs/2505.23836v3`) |
| `intake-3223` | `S3C-01` | `dive-verified` | `adopt_patterns` | 6 | Trust Disabled, Code Executed: Arbitrary Code Execution in Unsloth's Model Loader (CVE-2026-... (`https://www.pillar.security/blog/trust-disabled-code-executed-arbitrary-code-execution-in-unsloths-model-loader`) |
| `intake-3224` | `S3C-02` | `dive-verified` | `adopt_patterns` | 7 | Inspecting the Inspector: RCE in MCP's Official Debugging Tool (GHSA-q978-78c7-phqw / CVE-20... (`https://www.pillar.security/blog/inspecting-the-inspector-rce-in-mcps-official-debugging-tool`) |
| `intake-3225` | `S3C-03` | `dive-verified` | `adopt_patterns` | 6 | abetlen/llama-cpp-python Security Advisory (GHSA-56xg-wfcc-g829 / CVE-2024-34359): Critical ... (`https://github.com/abetlen/llama-cpp-python/security/advisories/GHSA-56xg-wfcc-g829`) |
| `intake-3226` | `S4-01` | `dive-verified` | `adopt_patterns` | 7 | Efficient Inference for Noisy LLM-as-a-Judge Evaluation (Chen et al., Jan 2026) (`https://arxiv.org/abs/2601.05420v1`) |
| `intake-3227` | `S4-02` | `dive-verified` | `worth_investigating` | 7 | beamster/Qwen3.8-Flash-Next-Sushi-3bpw (@ee3d8044): 49.33 GiB EXL3 MCG K3 w14 Single-MI210 C... (`https://huggingface.co/beamster/Qwen3.8-Flash-Next-Sushi-3bpw`) |
| `intake-3228` | `S4-03` | `dive-verified` | `adopt_component` | 7 | ggml-org/llama.cpp PR #32217 (Merged, pwilkin): Canonical 1,092-Tensor Inkling-2 Text+Vision... (`https://github.com/ggml-org/llama.cpp/pull/32217`) |

## Existing-Entry Updates & Locator Fix (25 Distinct IDs)

| Existing ID | Update Count | Action / Highlights |
|---|---:|---|
| `intake-160` | 1 | append_note |
| `intake-325` | 1 | append_note |
| `intake-1193` | 1 | cross-ref/enrichment |
| `intake-1200` | 1 | cross-ref/enrichment |
| `intake-1756` | 1 | cross-ref/enrichment |
| `intake-1924` | 1 | cross-ref/enrichment |
| `intake-2200` | 2 | append_note |
| `intake-2797` | 1 | cross-ref/enrichment |
| `intake-2812` | 1 | cross-ref/enrichment |
| `intake-2877` | 1 | cross-ref/enrichment |
| `intake-2886` | 1 | cross-ref/enrichment |
| `intake-3055` | 1 | append_note_and_cross_references_no_duplicate |
| `intake-3057` | 1 | append_note_and_cross_references_no_duplicate |
| `intake-3058` | 1 | **EXPLICIT LOCATOR FIX** (`url` → `https://github.com/alesha-pro/llm.asm/tree/main/04-ring1-kernel-surgeon`, `source_type: repo`, `claim_index: 5` re-anchored to `hv/surgeon.c:L307-L308`, 7/7 anchors pre-verified) |
| `intake-3089` | 1 | cross-ref/enrichment |
| `intake-3090` | 1 | cross-ref/enrichment |
| `intake-3095` | 1 | cross-ref/enrichment |
| `intake-3104` | 3 | cross-ref/enrichment |
| `intake-3105` | 3 | cross-ref/enrichment |
| `intake-3118` | 1 | append_note_and_cross_references_no_duplicate |
| `intake-3119` | 1 | append_note_and_cross_references_no_duplicate |
| `intake-3122` | 1 | cross-ref/enrichment |
| `intake-3123` | 1 | cross-ref/enrichment |
| `intake-3124` | 1 | cross-ref/enrichment |
| `intake-3125` | 2 | cross-ref/enrichment |

## Wave-Cap-4 Closure & Declined Secondary Leads

All Wave-1..Wave-4 high-ROI surfaced leads were ingested and verified. Secondary/low-ROI leads explicitly declined at Wave Cap 4 (recorded in bearing deep dives & `dive_corrections`):
- `jstockdale/heretic` (6-star un-consolidated fork — monitor only; Stage 4 locked to self-owned `maya-ik2` runtime banks).
- `Claude-Opus-4-5-System-Card.pdf` (realism classifier origin already audited directly in `intake-3185` / `intake-3205`).
- `obsidianmd/eslint-plugin`, `PyJSONCanvas`, `stephango.com/file-over-app`, and cosmetic Obsidian themes/plugins (zero code or redundant with `intake-3191` Spec 1.0 audit).
- `ashhart/TensorFold#5193` (public Vulkan cmd-buffer batching — superseded by `#5684` `intake-3204`), `beamivalice/sushi` (superseded by `ddalcu/sushi` `intake-3217`).
- Pillar Security `open-and-shut` (shares `CVE-2026-119025` root cause with `intake-3224`) & `look-dont-load` (beta Unsloth Studio unused on EPYC).
- Sweep-4 secondary citations (`yiqunchen/debias-llm-as-a-judge` MIT R package already inspected under `intake-3226`; `llama.cpp#32366` / `#32381` recorded directly as `INK2-PORT-1` action items under `intake-3228`; `beamster/Qwen3.8-Flash-Next-Sushi-4bpw` BF16 `ngram_table.bin` recorded under `intake-3227`).
<!-- END BATCH 2026-11-30-xdistilled -->
