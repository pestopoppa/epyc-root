# Research Intake Deep Dives — 2026-12-19 (`intake-20261219-dec19`)

- **KB Range:** `intake-4300`..`intake-4341` (`42` new entries) + `intake-4221` (mandatory full re-read)
- **Policy Verification:** `stage2-quality/v1` `PASS exit=0` (`report_sha256=f15c2b2ad5589ca0`, `0` findings/warnings across `43` entries, `15` workers, Waves 0–2); claim-grouped SC76 `0 not_entailed` across `314` anchored claim groups (`45` overrides applied in `sc76_overrides.json`).
- **Stage-3 Plan:** [`stage3-plan.md`](stage3-plan.md)

| Run ID | KB ID | Wave | Worker | Disposition | Title |
|---|---|---|---|---|---|
| `d01` | `intake-4300` | 0 | `w1.md` | `monitor` | Thin Matrix Multiplication in O(N²) Time |
| `d02` | `intake-4301` | 0 | `w1.md` | `integrated` | Strata Mistral 5 Nano sm_86 CUDA rewrite |
| `d03` | `intake-4302` | 0 | `w1.md` | `integrated` | Mistral-5-Nano-95B-A7B-Uncensored-Strata model card |
| `d04` | `intake-4303` | 0 | `w2.md` | `integrated` | NemoChonk SM120 TP2 recipe and low-level scheduling principles |
| `d05` | `intake-4304` | 0 | `w2.md` | `monitor` | PTE tuning: sparse read-only Linux page-permutation adapters |
| `d06` | `intake-4305` | 0 | `w2.md` | `integrated` | LOP3-NET: learned ternary circuits as immediate machine instructions |
| `d07` | `intake-4221` | 0 | `w3.md` | `knowledge_only` | Transmeta firmware instruction experiment — mandatory full reread |
| `d08` | `intake-4306` | 0 | `w3.md` | `integrated` | llama.cpp b13495 — dedicated pre-tokenizer regex engine |
| `d09` | `intake-4307` | 0 | `w3.md` | `integrated` | llama.cpp b13499 — strided attention-output gate |
| `d10` | `intake-4308` | 0 | `w4.md` | `integrated` | REPL Mode: Write Code, Not Tool Calls |
| `d11` | `intake-4309` | 0 | `w4.md` | `monitor` | Rethinking Vector Search in Databases with Local Indexes (DuckIR) |
| `d12` | `intake-4310` | 0 | `w4.md` | `monitor` | DuckIR: A DuckDB extension for Information Retrieval |
| `d13` | `intake-4311` | 0 | `w5.md` | `declined` | Why JEPA and LeJEPA Can Fail at Every Global Optimum: A Mathematical Impossibility Result  |
| `d14` | `intake-4312` | 0 | `w5.md` | `knowledge_only` | jsmy-CTH/why-jepa-can-fail (Lean 4 formalization of Why JEPA and LeJEPA Can Fail at Every  |
| `d15` | `intake-4313` | 0 | `w5.md` | `declined` | The Modular Geometric Brain & Weights-Only Frontier MRI (CORTEX Paper III, v49.0) |
| `d16` | `intake-4314` | 0 | `w6.md` | `integrated` | Role-specialized Qwen4 versus Qwen3.8-Flash-Next coding account |
| `d17` | `intake-4315` | 0 | `w6.md` | `integrated` | Skydive loop teardown and public-API rebuild account |
| `e01` | `intake-4316` | 1 | `w1a.md` | `monitor` | Thin Matrix Multiplication in O(N²) Time |
| `e02` | `intake-4317` | 1 | `w1a.md` | `integrated` | Nano 95B-A7B on one to four RTX 3090s |
| `e03` | `intake-4318` | 1 | `w1a.md` | `integrated` | NemoChonk SM12x TP2 optimization patch |
| `e04` | `intake-4319` | 1 | `w1b.md` | `monitor` | Registry PR #744: reproducible portable server and exhaustive deployment checks |
| `e05` | `intake-4320` | 1 | `w1b.md` | `monitor` | File-backed PTE adapter C implementation |
| `e06` | `intake-4321` | 1 | `w1b.md` | `integrated` | LOP3 Boolean-network CUDA compiler and CPU portability |
| `e07` | `intake-4322` | 1 | `w1c.md` | `integrated` | vocab : replace std::regex with a dedicated pre-tokenizer regex engine by ngxson · Pull Re |
| `e08` | `intake-4323` | 1 | `w1c.md` | `integrated` | models : apply the attention output gate to the strided view, drop the cont by am17an · Pu |
| `e09` | `intake-4324` | 1 | `w1c.md` | `integrated` | REPL Mode: Write Code, Not Tool Calls |
| `e10` | `intake-4325` | 1 | `w1d.md` | `monitor` | PDX: A Library for Fast Vector Search and Indexing (cwida/PDX) |
| `e11` | `intake-4326` | 1 | `w1d.md` | `monitor` | SuperKMeans: super-fast clustering for high-dimensional vector embeddings (cwida/SuperKMea |
| `e12` | `intake-4327` | 1 | `w1d.md` | `monitor` | A Super Fast K-means for Indexing Vector Embeddings |
| `e13` | `intake-4328` | 1 | `w1e.md` | `monitor` | Stop Indexing at Full Precision: Revisiting Clustering for Vector Embeddings |
| `e14` | `intake-4329` | 1 | `w1e.md` | `declined` | CORTEX Studio — Artificial Cognition (repository README audit) |
| `e15` | `intake-4330` | 1 | `w1e.md` | `knowledge_only` | vllm-nemochonk-sm12x image README (local-ai-images@8c487d8) |
| `e16` | `intake-4331` | 1 | `w1f.md` | `integrated` | [Mistral 5] Fuse Gated DeltaProduct Householder decode in Triton by Sifr-Dev · Pull Reques |
| `e17` | `intake-4332` | 1 | `w1f.md` | `monitor` | Mistral 5 Nano - NemoChonk 95B (Preview) |
| `e18` | `intake-4333` | 2 | `w2b.md` | `integrated` | Unicode case splitting correction for GPT4O and TEKKEN |
| `e19` | `intake-4334` | 2 | `w2b.md` | `integrated` | Initialize regex match outputs for warning-clean builds |
| `e20` | `intake-4335` | 2 | `w2a.md` | `integrated` | Strata NemoChonk module inventory and retained code audit |
| `e21` | `intake-4336` | 2 | `w2b.md` | `integrated` | LOP3 learned gate layers and portable truth-table export |
| `e22` | `intake-4337` | 2 | `w2c.md` | `integrated` | GGUF X-Ray implementation audit |
| `e23` | `intake-4338` | 2 | `w2c.md` | `integrated` | PR16 SM80/SM89 and software E4M3FN audit |
| `e24` | `intake-4339` | 2 | `w2c.md` | `monitor` | NemoChonk README architecture and ROCm boundaries |
| `e25` | `intake-4340` | 2 | `w2a.md` | `integrated` | Strata live cache policy and synchronization |
| `e26` | `intake-4341` | 2 | `w2a.md` | `integrated` | Strata Ampere offload measurements and staging protocol |
