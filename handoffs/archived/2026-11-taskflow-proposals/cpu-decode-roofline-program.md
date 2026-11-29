# Archived unaccepted taskflow proposals from cpu-decode-roofline-program.md (2026-11-29)

- [ ] **PC-4 — qwen35moe prefill barrier/graph-fusion candidate, seeded into the AK loop.** Default-off, `llama.cpp-experimental` from the current production tip (the "v7 promotion branch" reference is stale). Target: fewer graph-node/OpenMP dispatches around the frontdoor's prefill same-input compute islands before touching IQK dot kernels. Acceptance: exact-output smoke plus a repeated p8192/n1 profile showing lower libomp spin/pause share and lower wall time, judged by the AK CPU screen's floor.
      · class: inference
      · section: First actions (zero-inference / design)
  - [ ] **PC-4.p1** [inference] Record the current production tip commit of llama.cpp-experimental (not the stale v7 promotion branch) and list the qwen35moe frontdoor prefill same-input compute islands with their graph-node and OpenMP dispatch counts. NEEDS-OWNER
        · done when: A notes file exists that records the base commit hash and a per-island table of graph-node and OpenMP dispatch counts.
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: PC-4
  - [ ] **PC-4.p2** [inference] Implement a default-off barrier/graph-fusion option for those prefill islands in llama.cpp-experimental, leaving IQK dot kernels untouched. NEEDS-OWNER
        · done when: The project builds with the option off by default, and the diff touches only the fusion/dispatch path and its option flag.
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: PC-4
  - [ ] **PC-4.p3** [inference] Run the exact-output smoke test with the fusion option off and on. NEEDS-OWNER
        · done when: The smoke-test outputs are byte-identical between the off and on runs, and the result is recorded as PASS.
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: PC-4
  - [ ] **PC-4.p4** [inference] Run repeated p8192/n1 profiles with the option off and on, then compare libomp spin/pause share and wall time against the AK CPU screen floor. NEEDS-OWNER
        · done when: A table lists per-run libomp spin/pause share and wall time for both settings, with a PASS or FAIL verdict against the AK CPU screen floor.
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: PC-4

- [ ] **RT-2 — What it emits, plus the EOR rider and the chance baselines.** COMPUTE-GATED — FILE ONLY.
  Per MoE layer: top-k expert-index tensor `[samples, tokens, top_k]` (SCH) plus per-expert rank/mask
  (SRP); m ∈ {4, 16, 64, 256}; 512-token samples × 2,048 per domain sufficed. SRP needs no simulator;
  SCH needs the incremental oracle (**201 lines**, `41_sch_calc.py:12-212` — *not* the "20-line"
  figure, already corrected in-index). **Rider**: emit **EOR/IR_t** alongside —
  `|E_t ∩ E_{t-1}| / K` over the same top-k tensor SRP already consumes, free once the tap exists.
  Chance baselines, mandatory so a number is interpretable: **8/256 = 3.13%** (qwen35moe),
  **10/512 = 1.95%** (qwen4exp), against DeepSeek-V2-Lite's 9.38% where ReMoE's baseline was already
  2.91× chance. `intake-1338#01`.
  *Rider 2026-09-23 (intake-1524#03; compute-gated, file only):* cross-artifact route-set agreement — run the ported tap on a
  reference GGUF (Q8_0/BF16 experts) and a Q4_K candidate of the SAME model over the IDENTICAL token stream; emit per-layer
  top-k Jaccard, the share of token-layers with at least one replaced expert, a repeat floor and a chance baseline, labelled
  occurrence-only (not damage). v10 `llama-quant.cpp:304-307` never quantizes `ffn_gate_inp`, so flips come from upstream
  perturbation. Absorbs RT-3 (BLOCKING hazard, read before writing tap code): a flat read of a strided router tensor makes every expert appear exactly k times with sub-chance reuse; read row-by-row with ggml_backend_tensor_get at offset i * t->nb[1] (ggml/src/ggml.c:5373, src/llama-graph.cpp:1987; intake-1336#00).
      · section: Tasks
  - [ ] **RT-2.p1** [non-inference] Port the MoE routing tap to emit per-layer top-k expert-index tensors [samples, tokens, top_k] and per-expert rank/mask (SRP), with SCH computed via the incremental oracle at 41_sch_calc.py:12-212. NEEDS-OWNER
        · done when: Tap source reads router rows with ggml_backend_tensor_get at offset i*t->nb[1] (no flat read), and output exists for m in {4,16,64,256} at 512-token samples x 2048 per domain.
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: RT-2
  - [ ] **RT-2.p2** [non-inference] Emit EOR/IR_t per MoE layer as |E_t ∩ E_{t-1}|/K computed from the same top-k tensor the SRP output consumes. NEEDS-OWNER
        · done when: An EOR/IR_t output exists per MoE layer, and a two-token toy input produces the hand-computed overlap ratio.
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: RT-2
  - [ ] **RT-2.p3** [non-inference] Attach chance baselines to every reported tap number: 8/256=3.13% (qwen35moe), 10/512=1.95% (qwen4exp), and DeepSeek-V2-Lite 9.38% (ReMoE 2.91x chance). NEEDS-OWNER
        · done when: A grep of the report finds the 3.13%, 1.95%, and 9.38% baseline labels beside each metric line, with no unlabelled numeric result.
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: RT-2
  - [ ] **RT-2.p4** [non-inference] Run the ported tap on a Q8_0/BF16 reference GGUF and a Q4_K candidate of the same model over an identical token stream, emitting per-layer top-k Jaccard and replaced-expert share. NEEDS-OWNER
        · done when: Output has per-layer Jaccard, share of token-layers with at least one replaced expert, repeat floor, and chance baseline, all labelled 'occurrence-only (not damage)', with matching token-stream checksums.
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: RT-2
