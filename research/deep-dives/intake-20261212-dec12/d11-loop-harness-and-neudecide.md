# d11 — Loop Rust Harness v0.7.1 + NeuDecide 55M speech-to-tool-call (intake-3943/3944/3945)

Read: `fetched/intake-3943.txt` + `repos/loop` (truncate.rs, docs/design/runtime.md, docs/probes/linux-live-check.md, install.sh); full `intake-3944_pdf.txt` (17+ pages, tables, appendices skimmed after Sec. 10); `intake-3945.txt` + `repos/neudecide` (model.py, grammar.py, pyproject). Cross-checked `ref-orch/src/{session/side_effect_journal.py,tool_policy.py,tool_output/}` and `handoffs/active/{harness-program,speech-and-multimodal}.md`.

## Verified vs PDF-only
| Claim | Source | Status |
|---|---|---|
| Single permission gate, fail-closed, decision record before call | PDF Sec 5.3 (+ repo design docs) | design verified in docs; numbers none |
| Crashed turns marked *uncertain*, not retried | README (anchored) | **verified** |
| Crash recovery "400 random trials, 0 lost work" | NOT in README or PDF. Repo `docs/probes/linux-live-check.md`: **1,400 trials**, 0 lost acknowledged mutations, 0 duplicate effects (commit 8180235, vendor-run) | **brief corrected** |
| 50,000-byte tool-output cap | `truncate.rs` `DEFAULT_MAX_BYTES = 50_000`; PDF 7.3 | verified in source |
| 103 MiB median peak, 0 OOM / 260 trials, 38k tokens/task, 2.4 s CPU | PDF only, pre-release **v0.7.0** (1dc7ef4), gate allow-all, sandbox off, 13 small tasks, vendor-run | **stage1-unverified; no Stage 3 numeric use** |
| SWE-bench Lite 270/300 | PDF only; Loop used 569M input tokens vs Pi 242M (contradicts token headline on long tasks) | stage1-unverified |

## Loop patterns vs our orchestrator
- **Crash safety:** we already have a stricter equivalent: `side_effect_journal.py` (prepare -> dispatched -> confirm, SQLite WAL `synchronous=FULL`, crash -> `uncertain`, no blind replay, explicit resolution for non-idempotent tools). Nothing to adopt; Loop's crash trial design (seeded random kill points, 0 dup effects) is a good test template.
- **Permission gate:** `tool_policy.py` has layered allow/deny (deny wins). New ideas: refuse when decision record can't be written; hash args in the record; child = parent policy + one tightening layer; project may tighten, never loosen.
- **Bounded output:** new for us if `tool_output/compress.py` lacks it: shell keeps the TAIL and spills full output to a temp file whose path is given to the model; reads/searches keep the head; web 2 MiB then 50,000 B.
- **Context discipline:** skills listed by name+description only; compaction keeps ~20k recent tokens; relevant to **UFH14-TOOLS-1** (still `[ ]` OPEN in harness-program.md: count/cap model-visible tools per role).
- **Not adopting:** Rust rewrite, Podman sandbox (Linux network/allowWrite not enforced; High defects D2/D3 in their own probe).

## NeuDecide
Architecture: streaming FastConformer-style audio encoder (28.7M, 12.5 Hz frames) -> tool encoder (11.8M, cross-attn KV from audio + tool JSON tokens) -> 8-layer GQA decoder (15.0M), width 512, 8,192 BPE; llguidance constrains output to the tool schema. Runtime: three ONNX Runtime CPU sessions (`threads` option); no PyTorch path. Vendor latency (q4): 46 ms M3, 82 ms S24+, 206 ms Pi 5. SLURP: 75.5% tool acc / 37.5% exact (10 tools).
Versus ours: cascade whisper.cpp HIP -> /v1/voice/turn -> TTS (CS-21), VAD + semantic EOT (CS-22), CS-47 turn-end bake-off, d1-Omni-2B (intake-2553) turn-taking test pending human-recorded strata. (The 124 ms whisper median in the brief was not found by grep in speech-and-multimodal.md.) NeuDecide is a *decision* model, not an EOT detector; English-only vs our en/it/de/fr; no transcript, no confidence, fires on noise; 10-tool ceiling vs ~110 tools. Only plausible niche: bounded fast-command pre-router behind VAD with a "no action" tool. Verdict: monitor.

## Hardware principles (MI210 / Zen 5)
Neither source has kernel-level content. MI210: nothing (ORT CPU EP; no ROCm path needed; harness is host CPU). Zen 5: Loop's low idle CPU/RSS only matters as headroom against decode threads on SMT-sibling cores; NeuDecide ONNX int8/q4 could use AVX-512 VNNI via ORT, unmeasured.

## Proposed tasks
UFH14-TOOLS-1-LOOP-TAIL-SPILL; UFH-GATE-FAILCLOSED-DECISION-RECORD-1 (audit only). See JSON.

Artifact audit: clean (install.sh is curl|bash with SHA-256 verification, not run; NeuDecide deps lower-bounded only and weights fetched from HF at unpinned revision by default — noted, not malicious; no prompt injection found).
