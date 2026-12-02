# Sweep 2b — Harness quarantine, Inkling GGUF/DSpark, looped eval JSONL (2026-12-02)

lane_head: 6218fc00b7f128f711fd33eed1adbc17f949695a

## Quarantine resolution
Not settled from fetched sources. harness-adapters README (intake-3315) has zero mentions of UltraTerminal or coding_baseline; `quarantine_only` + `verified: false` are blanket flags on all Tasksmith/synthetic configs (v1-v4). LICENSES.md (intake-3319) is silent on quarantine. pi_adapted_tasks.txt has 1431 unique IDs (swe 522, cedar 549, openfga 351, tasksmith 9; own count). Next: fetch the UltraTerminal card.

## intake-3315 harness-hub/harness-adapters dataset card (Harbor/OpenEnv coding envs, quarantine_only configs)
- Every Tasksmith/synthetic config row retains usage: quarantine_only and verified: false; tasksmith_gap_v2 has 13 unique native tasks (7 quality-verified, 6 unverified, 11 sources blocked).
- qwen38_coding_audit_v1 has 6 measured rows with 8 graded Qwen3.8-27B attempts each, solve counts 0/8,0/8,1/8,0/8,0/8,2/8, plus 1 incomplete record.
- scale800 scoring uses thinking-off, 2,000,000-token attempt budget, 4-of-4 or 8-of-8 valid attempts; stratified sample 158 of population 825.
- Card contains NO mention of UltraTerminal or a coding_baseline config: the quarantine_only anomaly is not explained by this source.

Notes: Quarantine_only is a blanket flag on all Tasksmith/synthetic rows; it is a usage restriction, not a defect. Source is a different dataset (harness-adapters/agentic-coding-envs) than UltraTerminal.

## intake-3316 Inkling-2-Mini pi-adapted GGUF (merged Q8_0 + F16 LoRA)
- Two artifacts: merged Q8_0 (~28 GB) and F16 LoRA-only GGUF (~27 MB) applied over ggml-org/Inkling-2-Mini-GGUF Q8_0 via llama serve --lora.
- Reported gains (vLLM, not llama.cpp): Terminal-Bench 2.1 56.2%->70.8% pass@3; SWE-bench Pro 66.7%->70.6%.
- Efficiency: 22%/33% fewer tool calls, 38%/40% fewer output tokens.
- GGUF files NOT re-evaluated through llama.cpp; quantized base (IQ4_NL, NVFP4) drifts from adapter training; only Q8_0 recommended.

Notes: Quant file list in the README: Q8_0 merged, lora-F16, base Q8_0 (ggml-org). IQ4_NL/NVFP4 mentioned only as base options. MI210 (gfx90a): no ROCm/HIP evidence in the card; Q8_0 28 GB fits MI210 64GB, but Inkling-2 arch support in ROCm llama.cpp is unverified; LoRA on EPYC CPU also unverified. Card is a 3.9 KB README, not a file tree, so exact sizes are "about".

## intake-3317 Intuit Inkling-2-Mini DSpark draft (3-layer, block 8)
- DSpark draft: 3 layers, hidden 2304, block size 8 (anchor + 7 draft tokens), taps target layer visits 5,23,41,48, ~606 MB bf16.
- H200 TP1 greedy: mean 2.98x speedup, accept length 4.36, versus bundled DSpark 2.67x / 3.81.
- Trained on the base Inkling-2-Mini target hidden states (speculators 0.8.0, 3 epochs) with target-regenerated thinking-on responses.
- Compatibility with the pi-adapted LoRA/merged model is NOT stated; draft was trained against the base model only, and runtime is vLLM (Hopper kernel workaround PR #69104), no llama.cpp/ROCm path.

Notes: Target is described as "looped MoE, 24 layers run as 48 layer visits, NVFP4 + MXFP8". The pi-adapted model is a LoRA on the same weights, so acceptance may shrink but is unmeasured. Speedups are H200 numbers, not MI210.

## intake-3318 pi_adapted_tasks.txt: task ID list for pi adapter training
- The file is a whitespace-separated list of 1431 unique task IDs with no headers or licences.
- Composition by ID prefix: 549 cedar_authorization, 351 openfga (230 list-objects + 121 check), 522 SWE-style repo.hash.mutation IDs, 9 tasksmith.
- Contains 9 tasksmith-* IDs; the harness-adapters card says Tasksmith rows are quarantine_only/verified:false, so any overlap with training is a governance question the file cannot answer.
- No coding_baseline/UltraTerminal labels in the file; cross-check to UltraTerminal needs the UltraTerminal row inventory.

Notes: IDs counted by this dive (python split): swe 522, cedar 549, openfga 351, tasksmith 9. Whether these 9 tasksmith IDs correspond to quarantined configs is unverified.

## intake-3319 UltraTerminal LICENSES.md
- No single blanket licence; each task retains its source licence and notices.
- Coding baseline licences are recorded per row (source_license_spdx); a missing task-bundle licence is not inferred.
- Cyber authorization fixtures are Apache-2.0 from Cedar and OpenFGA.
- This aggregation grants no additional rights to upstream material: reuse requires per-row licence checks.

Notes: LICENSES.md says nothing about quarantine/usage flags; the quarantine_only anomaly is separate from licensing.

## intake-3320 Looped-Qwen3.8-Flash-Next eval_flash_full file tree (10 JSONL)
- 10 JSONL files, paired T1/T2 across 5 suites: aime_2025, gpqa_diamond, humaneval_plus_direct, humaneval_plus_think, livecodebench_v6.
- Sizes: aime T1 1,675,547 B / T2 1,002,948 B; gpqa T1 9,487,659 / T2 5,548,510; livecodebench_v6 T1 16,260,586 (LFS) / T2 9,991,799.
- Total ~44.7 MB, small enough to download and re-score offline on EPYC; only livecodebench_v6_T1 is LFS/Xet.
- Tree lists files only: T1/T2 meaning (temperature? run?) is not defined here; row counts unknown.

Notes: Own sum of listed sizes ~44.7 MB. Whether files hold per-sample correctness or only generations is unknown until opened.

## Actionables
- S2B-1: Fetch UltraTerminal dataset card (not the harness-adapters card) to settle the coding_baseline quarantine_only anomaly (harness-adapters README has 0 mentions of UltraTerminal/coding_baseline; LICENSES.md is silent on quarantine.)
- S2B-2: Cross-check 9 tasksmith-* IDs in pi_adapted_tasks.txt against tasksmith_gap_v1..v4 quarantine_only rows (Quarantined rows may have entered adapter training.)
- S2B-3: Smoke-test F16 LoRA GGUF + Q8_0 base on MI210 via ROCm llama.cpp, then measure alpha for DSpark with adapter active (Card gives only vLLM scores; no llama.cpp/ROCm eval; DSpark drafter trained on base only.)
- S2B-4: Download 10 eval_flash_full JSONL (~44.7 MB) and inspect schema for paired T1/T2 re-scoring on EPYC (All T1/T2 pairs present; livecodebench T1 is LFS.)

## Surfaced sources
- https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted — intake-3316
- https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted-preview-GGUF — intake-3316
- https://huggingface.co/ggml-org/Inkling-2-Mini-GGUF — intake-3316/3317
- https://huggingface.co/thinkingmachines/Inkling-2-Mini — intake-3317
- https://huggingface.co/datasets/harness-hub/agentic-coding-envs — intake-3315
