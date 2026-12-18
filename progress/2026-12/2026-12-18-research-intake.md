# Research Intake — 2026-12-18 Morning Brief (`intake-20261218-dec18`)

- **Lane head:** `f87894be7` (`epyc-root`) · **Plan:** [`research/deep-dives/intake-20261218-dec18/stage3-plan.md`](../../research/deep-dives/intake-20261218-dec18/stage3-plan.md)
- **Coverage:** `43` submitted sources (`35` new external + `1` inline = `36` primary `intake-4240..4275` + `7` exact KB re-encounters: `intake-693`, `1260`, `3993`, `4154`, `4155`, `4205`, `4206`) + `3` Stage-2b Wave-1 expansions (`intake-4276..4278`; `1` duplicate `MiniMax-AI/MFlashKV` skipped) = **`46` evaluated entries (`39` new KB entries)**.
- **Verification:** `36/39` new entries cryptographically anchored (**`171/171` `found: true`**, `8,387` total verified marks); `3` honestly `stage1-unverified` (`intake-4250` `paper.pdf`, `intake-4259` `perplexity-hydra-1.pdf`, `intake-4275` `INLINE-1`). 4 parallel Haiku SC76 audits + grouped 5-claim recheck: `0` contradictions, `0` swapped indices, `0` truncated quotes.
- **Colab INF-89 (`202.4 G4-h` pool, `4.26 h` burned, `~198.2 h` remaining):** Headline committed ceiling stays **`14–34 h` (`0 G4-h` added)**; `Platonic` is EPYC-CPU-first with optional `<0.5 G4-h` held behind explicit eligibility review; `REINFORCE-K` and `CoMO` held `M2` at `0 G4-h`; `COLAB-EIR-CHECKOUT-RECONCILE-1` reconciles stale `EIR@ed80dce67` and the Dec 17 `Tsuki` `DROP` row (`EIR@4842aca0f`).
- **Key Operator Carryovers & Clarifications:**
  - `Voltron-1.4-mini` (`intake-4264/4265`): PRIMARY `graphene-root` `LFM3-1.7B` upgrade carryover retained; `M8.5` kept separate (`vllm_transmute_plugin.py:230-256` copies mmap to device; `llama.cpp` lacks `lfm3`; LFM Open License v1.0 `$10M` threshold).
  - `Freefall` vs `OpenSkydive` (`intake-4273/4274`): dry-run-only macOS probe prioritizing `Freefall` (MIT) via SSH local forwards to EPYC `:8000` and MI210 `whisper.cpp`.
  - `Pluralis/lampas` (`intake-4261/4262`): ARC compression declined for **both** 2× MI210 and experimental CPU+GPU hybrid (`-ncmoe` / `llama-moe-cache` / partial `-ngl`) — PCIe Gen4 x16 (`~25 GB/s`) transfers activations in `~2–14 µs` (decode) / `~0.07 ms` (32-tok chunk) / `~0.3 ms` (8 MB) vs `~2–4 ms/hop` ARC coding overhead. Slow-round inflation term retained (`K1`).
  - `Recirculation` (`intake-1260`): arXiv now `2608.17981v3`; stays `M4` unbuilt.

## Landed Work Packages (`16` Boxes — `13 [non-inference]`, `3 [inference]`) + `16/16` Fresh Briefs

### Immediate Spare-Core Execution (`13 [non-inference]` -> `S3`, coordinated with `S0`)
1. `AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1` (`autopilot-program.md`)
2. `AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1` (`autopilot-program.md`, cc `memory-program.md`)
3. `AKX-NOISY-INCUMBENT-RECEIPT-CHECK-1` (`autokernel-akx-program.md`)
4. `HARNESS-AUTOFA-RESIDUAL-TAGGER-1` (`harness-program.md`)
5. `HARNESS-REPL-TOOL-AND-FINAL-RETRY-1` (`harness-program.md`)
6. `SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1` (`routing-program.md`)
7. `HARNESS-WORKER-MSG-EVIDENCE-AUDIT-1` (`harness-program.md`)
8. `COLAB-PLATONIC-RECALL-SCREEN-1` (`colab-training-program.md`, CPU-first; `<0.5 G4-h` gated)
9. `COLAB-EIR-CHECKOUT-RECONCILE-1` (`colab-training-program.md`)
10. `MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1` (`model-evaluation-queue.md`)
11. `DS41F-CONDMEM-AUDIT-PATTERNS-1` (`deepseek-v41-flash-evaluation.md`)
12. `EVAL-TTC-REFINEMENT-VS-COMP-SPLIT-1` (`eval-tower-program.md`)
13. `SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1` (`speech-and-multimodal.md` — Mac dry-run prep/harness)

### Staged / Next Silicon Window (`3 [inference]` -> `S1` GPU, cc `S2` CPU)
1. `HIP-TOPK-MOE-BITPACK-SHUFFLE-1` (`kernel-champion-and-promotion.md`, v14 `topk-moe.cu`)
2. `QUANT-ATOMICCHAT-AD-V2-KLD-1` (`quantization-and-low-bit.md`, MTP-capable `AD-Q4_K_M-v2` KLD vs `:8070`, cc `S2` for offline BF16/KLD if run on CPU)
3. `LLAMA-LFM3-ARCH-FORWARD-PORT-PLAN-1` (`kernel-champion-and-promotion.md`, experimental `lfm3` forward-port + CPU/MI210 parity smoke, cc `S2` CPU leg)

### 2026-12-18T16:35:02Z — Operator-approved forensic audit [B]

[A] f2f1be824 shipped stage2-quality/v1 (149 passed). [B] archived 14 compact audit reports/artifacts; filed dated errata, verdict/disposition/relevance corrections and honest PARTIAL labels; backfilled 34 JEPA + 6 Unsloth verified anchors; filed 7 recovery tasks with 7 fresh briefs, 0 added Colab G4-h (INF-89 14–34 h unchanged), and refreshed the PLE headline/brief and capability hashes. Validation results are reported with the execution receipt.

Next: owning sessions execute the bounded recovery gates; intake owner runs the approved Stage-2b recovery expansion.

### 2026-12-18T16:53:45Z — Recovery [C], SC76 reconciliation [D], launcher false-positive fix

[C] Filed `intake-4279..4299`, archived 7 worker dives and exact quality receipt, scoped v2 plan/session, eight monitor/cross-reference handoff updates, and Quest G7 self-correction; 0 new checkboxes, unchanged checkbox first lines, 0 added Colab G4-h. [D] Tightened 10 claim groups only in merged intake entries: haiku re-audit 6 entailed / 4 partial_ok / 0 not_entailed; rec-17#14 follows the prose nearest-cross-modal-neighbor comparison (94.2% vs 91.9%), with archived r6 erratum distinguishing the SCOT+ table row. Added 162 verified anchors, 8,589 total. `run_stage2_template.sh` regex fix and its existing regression-test edit are preserved untouched. Anchor validator, hub index check and bash syntax exit 0; pytest 83 passed / 1 failed and ruff F821 expose undefined pre-existing `RunBuilder`; plan validator exits 1 solely because mandatory capability-hash refresh changes the inventory bound by the immutable receipt (exact original inventory archived). No source worker/dispatch/manifest changes, commits or pushes. Evidence: `research/deep-dives/intake-20261218-recovery/validation-results.json`.

Next: operator decides whether to authorize the minimal test-fixture correction and immutable inventory-snapshot binding repair; filing owner then reruns the affected checks.
