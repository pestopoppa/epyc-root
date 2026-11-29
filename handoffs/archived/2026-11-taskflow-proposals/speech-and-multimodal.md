# Archived unaccepted taskflow proposals from speech-and-multimodal.md (2026-11-29)

- [ ] **CS-5 — build the PyTorch reference harness for both candidates**, measurement-only per D4, in `epyc-inference-research`, with pinned upstream commits. Precondition (absorbs the follow-up): any Step-Audio-2 use on transformers >= 4.56 needs the cache/kwargs fix or a pin to transformers 4.49 as in the official repo; strip the Chinese language tag from outputs.
  - It must run on ROCm gfx90a. That means patching Step's `token2wav.py` off its `.cuda()` hard-coding, and using the StepFun prompt format rather than the HF `tokenizer_config.json` chat template, which does not match training.
  - It emits CS-3 records.
  - Runtime note: the only vLLM on the host is the docker image `rocm/vllm:rocm6.4.1_vllm_0.10.1_20250909`, which bundles ROCm 6.4.1, while the host driver stack is ROCm 6.2.0-66. Prove the container actually runs on gfx90a before relying on it; plain PyTorch-ROCm is the lower-risk reference.
  - It is prepared now and runs in the CS-8 bench window.
  - CPU engineering qualification scope (2026-11-19): Qwen3-Omni-30B-A3B-Instruct at model revision `26291f793822fb6be9555850f06dfe95f2d7e695`, native source `e4235853125589c789f06a2dd83e9f4126df5e9d`, and Step-Audio-2-mini at its pinned native source. Question: does one real local audio turn complete and emit CS-3 with a live co-tenant sample? Stop-on-answer when one public JFK turn emits CS-3; stop-on-futility on the first terminal load/native/admission failure or deadline. Thinker/talker output caps bound the Qwen arm; engineering smoke only, gate-class = futility-only. This is engineering qualification, not a scored comparison or ROCm claim; the parent remains open for both arms and gfx90a.
  - 2026-11-19 reusable Step audio-generation compatibility adapter implemented in root lane `scripts/speech/cs5_step_adapter.py`: **8 model-free tests PASS**, retaining audio at every cache step, requiring cache disabled, explicit zero-encoder failure, raw/cleaned text separation and exception-safe instance/hook restoration. [Source identities and limits](../../docs/reports/cs5-step-audio-adapter-20261119.md). Research-harness integration, Qwen/Token2Wav and CS-3 emission remain; no new model execution or ROCm qualification. Parent stays open. [no-belief: tested compatibility seam only]
  - 2026-11-19 Step runner integration in `scripts/speech/cs5_step_reference.py`: **15 model-free tests PASS** across runner and adapter; pinned native Step/Token2Wav source overlays remove hard-coded CUDA placement, retain native prompt handling, synchronize completion timing and write CS-3 through the existing shared writer. Both actual pinned sources compile through the overlay with zero remaining `.cuda()` calls. [Runner API, pins and limits](../../docs/reports/cs5-step-reference-runner-20261119.md). Research packaging, Qwen and row qualification remain; no model execution, gfx90a or TTFA claim. Parent stays open. [no-belief: tested reference-runner integration only]
  - 2026-11-19 Qwen native runner integration in `scripts/speech/cs5_qwen_reference.py`: **22 model-free tests PASS** across both candidate APIs; native prompt/processor, required upstream/package/source pins, local-only inputs/loading, synchronized completion timing and shared candidate-specific CS-3 output. [Code blobs, interfaces and limits](../../docs/reports/cs5-qwen-reference-runner-20261119.md). No model/ROCm execution; environment/input sealing, research packaging and published qualification remain. Parent stays open. [no-belief: tested Qwen reference integration only]
  - 2026-11-19 one-shot reference job `scripts/speech/cs5_reference_job.py`: **29 model-free CS-5 tests PASS**; dispatches both APIs, admits prepared input/model inventory stat receipts without weight hashing, samples co-tenant state, preserves Python/native failures and refuses output reuse. [Code blobs, manifest contract and limits](../../docs/reports/cs5-reference-job-20261119.md). Real prepared environment/input receipts and row publication remain; no model execution or qualification. Parent stays open. [no-belief: tested executable reference-job seam only]
  - 2026-11-19 published `stt5-cs5-qwen-cpu-reference-r1-20261119`: publisher queued the real-turn smoke with the keeper; **not smoke PASS yet**. Private CPU environment imports actual Qwen APIs; both configurations pass stat/package/source admission for 84 prepared file receipts. [Runtime, receipt/launcher SHA-256 identities, sampler scope and stop rule](../../docs/reports/cs5-qwen-cpu-reference-row-20261119.md). Parent remains open for native results, Step, research packaging and gfx90a. [no-belief: prepared row publication; no model result]
  - [ ] **CS-5.p1** [inference] Prove PyTorch-ROCm executes a completed GPU tensor operation on gfx90a on this host, recording the ROCm stack version, before any model run. NEEDS-OWNER
        · done when: A device-proof record shows gfx90a and a completed GPU tensor operation with a PASS verdict.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-5
  - [ ] **CS-5.p2** [inference] Seal the prepared Qwen3-Omni environment and input stat receipts at revision 26291f793822fb6be9555850f06dfe95f2d7e695, then run one public JFK turn via scripts/speech/cs5_reference_job.py, stopping at the first CS-3 record or terminal failu NEEDS-OWNER
        · done when: A Qwen CS-3 record with a live co-tenant sample exists, or the job log records the terminal load/native/admission failure or deadline.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-5
  - [ ] **CS-5.p3** [inference] Seal the prepared Step-Audio-2-mini environment and input stat receipts at its pinned native source, then run one public JFK turn via scripts/speech/cs5_reference_job.py with the same stop rule as the Qwen arm. NEEDS-OWNER
        · done when: A Step CS-3 record with a live co-tenant sample exists, or the job log records the terminal load/native/admission failure or deadline.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-5
  - [ ] **CS-5.p4** [inference] Package the reference-run outputs and publish the CS-5 qualification row citing the device proof and CS-3 records, leaving the parent CS-5 item open for both arms and gfx90a. NEEDS-OWNER
        · done when: The published row cites the device proof and CS-3 records, and the parent CS-5 checkbox remains unchecked.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-5

- [ ] **CS-8 — run the interlocutor bake-off on the reference harness (CS-5), in gate order**, with the cascade measured on the same clips as the baseline. A candidate that fails a gate stops there. Gates:
  - **G1 language:** intelligible en and it speech output; de/fr recorded as a bonus.
  - **G2 paralinguistic perception** on the CS-4 set.
  - **G3 routing:** forced-policy compliance (D5) and tool-call slot quality, plus semantic fidelity and exact-value retention when revoicing orchestrator text.
  - **G4 serving:** TTFA, RTF, VRAM and repetition/corruption rate on the MI210 at BF16, plus a quantized proxy.
      · class: inference
  - [ ] **CS-8.p1** [inference] run the interlocutor bake-off on the reference harness (CS-5), in gate order , with the cascade measured on the same clips as the baseline. A candidate that fails a gate stops there. Gates: NEEDS-OWNER
        · done when: Run record holds a PASS/FAIL verdict per candidate per gate reached, with cascade baseline measured on the same clips, and the run ends at the first FAIL or after G4.
        · stop rule: Question: does each candidate clear gates G1 to G4 on the CS-5 harness, against the cascade baseline on the same clips? Effect vs error: a gate FAIL is a candidate effect; a harness precondition failure (e.g. encoder_calls 0) is an error th
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-8

- [ ] **CS-9 — measure GPU co-residency and CU partitioning for speech placement. (rescoped 2026-10-21 after operator ruling: frontdoor moves to a GPU with card 2)** This is the D3 decision input. Arms: (A) card 2 with 35B-A3B at np {1, 4, 16}; (B) card 1 with the 27B np4 and VL-30B, only if VRAM permits. For each arm, run the cascade and each candidate interlocutor concurrently. Record p95 LLM tok/s per slot plus speech TTFA/RTF. There is no CPU arm.
  - Then test soft partitioning: ROCm per-queue **CU masking** (`HSA_CU_MASK`, `hipExtStreamCreateWithCUMask`). First establish whether it works on gfx90a at all. **Established 2026-10-21 (queue row 7, `artifacts/speech-queue-20261021/result.txt`): it works on gfx90a; a disjoint mask isolates a 25% stream from a 75% one and unmasked interference is +31% on synthetic kernels, so LLM + STT/TTS co-residency on ONE MI210 is feasible to test with real tenants.** If it does, measure whether a speech CU reservation protects speech latency, and what it costs the LLM. MI210 has no hard compute partitioning, unlike MI300.
  - Also record real VRAM per co-tenant, replacing the estimates in *Facts*.
      · class: inference
  - [ ] **CS-9.p1** [inference] measure GPU co-residency and CU partitioning for speech placement. (rescoped 2026-10-21 after operator ruling: frontdoor moves to a GPU with card 2) This is the D3 decision input. Arms: (A) card 2 wit NEEDS-OWNER
        · done when: Run record holds, per arm and candidate, p95 LLM tok/s per slot, speech TTFA/RTF, and measured VRAM per co-tenant, plus a CU-mask row with PASS/FAIL on speech-reservation protection.
        · stop rule: Q: does speech co-reside with the LLM on card 2 (arm A) with speech TTFA/RTF still acceptable? Effect (miss) vs error (launch or metric failure). Checkpoint per arm. Stop at arm A answer. Futility: skip arm B if VRAM check fails.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-9

- [ ] **CS-12 — prepare the stack-change package that puts the cascade (whisper + qwentts) on the second MI210 beside 35B-A3B.** It uses the `stack-change` skill and one operator signature, and is coordinated with whichever package commissions 35B-A3B there.
  - Carry the standing rule from multimodal S-11a: **re-cut the capacity-gate speech-VRAM fold (whisper 2.06 + tts 2.62 GiB) and key the reservation on the service's device before speech returns to any GPU.** The reference patch is `artifacts/operator/inf41-capacity-gate-aux-vram-20260924.patch`, on orch branch `noninf/inf41-speech`.
  - Give each service its own `HIP_VISIBLE_DEVICES` and prove ggml linkage plus the engine's device line (Annex S).
  - Acceptance, carried from KVU-11b (rescoped 2026-10-21 after operator ruling: frontdoor moves to a GPU with card 2): re-run the live-contention harness with 35B-A3B generating on the same card AND with the CPU :8074 (Flash-Next) generating, and require **STT RTF < 0.5 and TTS first packet < 1 s**. Record the 35B-A3B slowdown from CS-9.
  - Landing this resolves the CPU speech collapse that led the operator to choose option D.
  - In the same package, fix the stale speech descriptions:
    - the registry `description` strings still say "HIP/gfx90a, MI210" for CPU services (research `orchestration/model_registry.yaml:2068,2163`, mirrored in orch `model_registry_full.yaml`);
    - the dashboard labels speech "GPU (MI210) · speech" (orch `src/api/routes/dashboard.py:2185`).
  - [ ] **CS-12.p1** [inference] Re-cut the capacity-gate speech-VRAM fold (whisper 2.06 + tts 2.62 GiB) so the reservation is keyed on each service's device, using artifacts/operator/inf41-capacity-gate-aux-vram-20260924.patch on branch noninf/inf41-speech as reference. NEEDS-OWNER
        · done when: The re-cut diff is in the stack-change package and the speech VRAM reservation key references the service's device, not a global pool.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-12
  - [ ] **CS-12.p2** [inference] Give whisper and qwentts separate HIP_VISIBLE_DEVICES settings and record ggml linkage and the engine device line for each per Annex S. NEEDS-OWNER
        · done when: The package lists a distinct HIP_VISIBLE_DEVICES per speech service and contains Annex S evidence of ggml linkage and the engine device line for each.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-12
  - [ ] **CS-12.p3** [inference] Re-run the live-contention harness with 35B-A3B generating on the same card and with CPU :8074 (Flash-Next) generating, and record the 35B-A3B slowdown from CS-9. NEEDS-OWNER
        · done when: The harness results file has both conditions, STT RTF < 0.5 and TTS first packet < 1 s in each, and the 35B-A3B slowdown value.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-12
  - [ ] **CS-12.p4** [inference] Replace the stale 'HIP/gfx90a, MI210' descriptions on CPU speech services in research orchestration/model_registry.yaml lines 2068 and 2163 and in orch model_registry_full.yaml, and change the dashboard speech label at orch src/api/routes/d NEEDS-OWNER
        · done when: A grep for 'HIP/gfx90a, MI210' on those CPU speech entries returns no matches, and the dashboard no longer shows 'GPU (MI210) speech' for CPU-placed speech services.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-12

- [ ] **CS-20 — build the voice-controller skeleton and the interlocutor backend interface** in `epyc-orchestrator` (proposed `src/voice/`).
  - Interface: `ingest(audio_chunk)`, `respond(turn) → stream of events {text_delta, audio_chunk, tool_call, end}`, `inject(text)`, `cancel()`, `health()`.
  - Test harness: WAV in → PCM/WAV out plus a JSONL event log, with no client (D7).
  - The transport abstraction must not assume the microphone is on the host, because the end state is remote laptop and phone access.
  - [ ] **CS-20.p1** [non-inference] Define the interlocutor backend interface in `src/voice/` with `ingest(audio_chunk)`, `respond(turn)` yielding `text_delta`/`audio_chunk`/`tool_call`/`end` events, `inject(text)`, `cancel()`, and `health()`. NEEDS-OWNER
        · done when: A unit test imports the interface, asserts all five methods exist, and asserts the four event type names are defined.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-20
  - [ ] **CS-20.p2** [non-inference] Implement the voice-controller skeleton in `src/voice/` against the backend interface, using a stub backend. NEEDS-OWNER
        · done when: A unit test drives ingest, respond, inject, cancel, and health on the stub backend and passes.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-20
  - [ ] **CS-20.p3** [non-inference] Build the no-client test harness that takes a WAV in, writes PCM/WAV out, and writes a JSONL event log. NEEDS-OWNER
        · done when: Running the harness on a fixture WAV produces an output WAV and a JSONL file where every line parses as JSON and carries an event type.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-20
  - [ ] **CS-20.p4** [non-inference] Add a transport abstraction in `src/voice/` that is injected, so no module there imports host audio device code. NEEDS-OWNER
        · done when: A grep of `src/voice/` finds no audio device imports, and a unit test passes using an in-memory transport double.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-20

- [ ] **CS-30 — port the audio encoder as an mtmd projector.**
  - Step: the Qwen2-Audio encoder plus the stride-2 adapter. Check reuse of the existing QWEN2A / whisper-enc projectors (`tools/mtmd/clip-impl.h:343-362`) first.
  - Omni: verify AuT parity.
      · class: non-inference
  - [ ] **CS-30.p1** [non-inference] Check whether the existing QWEN2A and whisper-enc projectors in tools/mtmd/clip-impl.h:343-362 can be reused for the Step audio encoder. NEEDS-OWNER
        · done when: A note on the experimental branch lists each of those projectors with a REUSE or NEW verdict and a one-line reason.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-30
  - [ ] **CS-30.p2** [non-inference] Port the Step Qwen2-Audio encoder and stride-2 adapter as an mtmd projector on an experimental branch pulled fresh from production. NEEDS-OWNER
        · done when: The mtmd tree builds and the Step audio-encoder parity check reports a PASS row.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-30
  - [ ] **CS-30.p3** [non-inference] Verify Omni AuT audio-encoder parity. NEEDS-OWNER
        · done when: The Omni AuT parity check reports a PASS row, recorded in the branch notes.
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: CS-30

- [ ] **S-19 — re-bench `worker_vision`'s contention pairs before it is ever made HOT again** (PACKAGE M-4; filed
  2026-10-03). Its three measured pairs described the old placement (184-191, `-t 8`); the package moved them to
  `unknown_pairs` with reason `placement_withdrawn` (declared withdrawal, NOT a re-measurement; stamp
  `5d772b2c` → `560d489b`). A hot tier flip without a re-bench leaves contention_gate blind for vision.
      · section: Speech tasks — opened 2026-07-31
  - [ ] **S-19.p1** [inference] re-bench `worker_vision`'s contention pairs before it is ever made HOT again (PACKAGE M-4; filed NEEDS-OWNER
        · done when: worker_vision's unknown_pairs entry (reason placement_withdrawn) is replaced by 3 re-measured contention pairs recorded under the current placement.
        · stop rule: Q: is worker_vision contention measurable on its current placement? Effect vs error: measured per-pair values, not withdrawal. Checkpoint after each pair. Stop-on-answer: all 3 pairs recorded. Futility: a pair cannot run or placement is wit
        · proposed-by: taskflow 2026-11-20T10:53Z        · parent: S-19
