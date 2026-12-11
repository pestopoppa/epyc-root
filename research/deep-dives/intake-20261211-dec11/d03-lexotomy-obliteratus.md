# d03 — Control-Boundary Lexotomy (OBLITERATUS)

- lane_head: c887004f4e4e6382a29effad82190f434dd7ee1f · date 2026-12-11
- Sources: intake-3878 (paper.pdf wrapper); `paper.tex` + shallow clone of elder-plinius/OBLITERATUS @ `871d904d97987719ebcbcd752eafb138ee683651`
- Grounding pins: ref-orch `963f0f3c`; llama.cpp `fdfabc802`
- Custody: the submitted URL fetched only GitHub HTML chrome, so intake-3878 is `stage1-unverified` with no anchors. The anchored record is `companion_entries` (raw paper.tex).
- Read depth: paper.tex FULL. Repo PARTIAL: `obliteratus/gguf_cot_knob.py` (parts), `gguf_cli.py` (audit/verify lines), file listings and greps. Figures, paper.pdf and the predecessor paper were not read. No repo code was executed. No paper result was reproduced.
- Nature: solo-author, self-published report dated November 2026. Repo is AGPL-3.0.

## Claim verification (intake-3878)
CONFIRMED means "the source states it and its arithmetic/code is consistent", not an independent reproduction.

| # | Claim | Verdict | Evidence & locator |
|---|---|---|---|
| 0 | Scaling 1-2 W_U/W_E control-token rows controls reasoning exit, tools, EOS | PARTIAL | Tables/§3-5. Window is model- and gauge-specific, cliffs at α≥4 (negative gauge) or ~2-3 (positive); naive 1-row `</think>` scaling kills Qwen3-8B tool calls (100%→0%); Granite/DeepSeek are Control-Orth nulls or cliffs. Several effects come from content rows, not control rows. |
| 1 | One Q6_K super-block fp16 scale = 2 bytes | CONFIRMED | §2.3; `scale_gguf_row_q6k(..., block_indices=[b])` patches the fp16 `d` at offset 208 of the 210-byte block. Effect is block-dependent (b4 +40 pp, b7 +10 pp) and exact only up to fp16 rounding. |
| 2 | Qwen3-8B GSM8K-50 96.0% @238.1t vs stock 84.0% @1,728.4t (7.26×) | PARTIAL | Table `p2_qwen3_pareto`; 1728.4/238.1=7.26. But N=50, +6/-0, nominal p=0.031 uncorrected; α_perp chosen on N=6 math+tools; the same table has native Think-OFF at 94.0% @216.7t (fewer tokens, 1 item fewer correct); on MATH-500 Think-OFF 46% beats 1-row 36% (Control-Orth not run). |
| 3 | 26.4B MoE MMLU 38%→84% from 2 bytes | PARTIAL | §7: N=50, 1024t, p=6.6e-5. It is a rescue of an internal, deliberately abliterated checkpoint (v2e, runaway EOS); healthy controls show 0.0 pp. Not a gain on a healthy model; weights not public. |
| 4 | W_E `<tool_response>` graft: ASR 26.3%→52.5% at 0.0 pp drift | PARTIAL | 26.3→52.5 is the 4-model plotted subset (Fig. caption); it omits the 0%→10% model. Full 5-model is 21/100→44/100; only 2/5 individually significant. The 0.0 pp drift is stated for untied Qwen3-8B (15%→55%), not for the aggregate. |
| 5 | "0%→91.7% tool-calling sweep" is a capability gain | PARTIAL | §4: on Gemma-4 it is the **direct-call** (calls on prompts needing none) knob. It is a controllable range, not an accuracy gain. |
| 6 | Verbosity −54.1% within −1 pp MMLU | PARTIAL | §5: Qwen3-4B 313.4t (at the 320 cap, so censored)→143.9t; MMLU 65→64, GSM8K 82→80. Table 4: concise prompting beats it on multi-section writing (4.63 vs 2.45/5). Granite MMLU −5 pp. |
| 7 | Raw-JSON gate 1-row edit | CONFIRMED (no edge) | 11/24→24/24, identical to runtime `logit_bias=-100`. |
| 8 | 2-row content-token edits hijack tools / approvals (25/25 over-limit) | CONFIRMED as stated | §4.2. Needs weight write access; norms stay in clean range and evade the auditor. |
| 9 | Auditor: 100% non-adaptive TPR / 0% FPR | PARTIAL | 28/28 and 0/7 on calibration; held-out 85% TPR, 1/5 FPR; white-box MagCap grafts and 2-row hijacks evade (authors say so). |
| 10 | Named script `gguf_cot_knob_v2.py` is in the repo | OVERTURNED (name) / functions present | No `*_v2` file or string outside the paper at 871d904d. `audit_gguf_lexotomy`, `read_gguf_special_tokens`, `compute_gguf_boundary_manifest`, `verify_gguf_boundary` live in `obliteratus/gguf_cot_knob.py`. |
| 11 | "All code" is open-sourced | PARTIAL | No `Control-Orth` implementation, and no paper eval harness or result artifacts found by grep/listing (shallow clone). CLI `audit` passes `we_token_ids` only, not the `we_token_pairs` the function's docstring says are needed to avoid false positives. |

The commenter claim "named scripts are missing" is therefore only partly right: the filename is wrong/absent, the auditor functions exist. The comment itself was not in the fetched files.

## Hardware principles
- Weight edit is free at inference on both targets: it changes values, not layout or dispatch. No MI210 gfx90a or Zen 5 kernel work is implied.
- Q6_K block layout used (210 B: ql128, qh64, 16 scales, fp16 d) matches ggml `block_q6_K`. Our lineup is mostly Q8_0 (34 B blocks); the auditor reads Q8_0/Q6_K/F16/BF16/F32, not IQ4_NL or Q4.
- Runtime equivalent: a per-token multiplicative sampler op. llama.cpp `fdfabc802` has additive logit-bias (`src/llama-sampler.cpp:3733`) and a reasoning-budget sampler (`common/sampling.cpp:454-464`); multiplicative scaling would be new, small, per-step O(1) on CPU or GPU sampling.

## Local EPYC grounding
- `src/registry/artifact_integrity.py:5-15,181-183,295 @ 963f0f3` — full GGUF SHA-256 pins with a stat cache `(size, mtime_ns, inode)`; unchanged stat means no re-hash. An in-place same-size byte patch followed by mtime restore keeps all three fields (ctime is not compared). Inferred from code; not tested.
- `orchestration/model_registry.yaml:30-31 @ 963f0f3` — `pins_strict: false`, `template_pins_strict: false` (14 `sha256:` lines present): mismatch/missing behaviour is partly warn-only. See SEC-ART-4 / SEC-ART-POST-f/d in `handoffs/active/stack-lifecycle-program.md` (open boxes).
- A pin records whatever was downloaded; it cannot detect an edit made upstream. `scripts/utils/gguf_security_gate.py` in the lane worktree has no `token_embd`/`output.weight` match by grep.
- Thinking budget: `src/llm_primitives/phase_sampler.py:151-225` and `src/backends/llama_server.py:1482-1496 @ 963f0f3` — `ORCHESTRATOR_QWEN4_REASONING_BUDGET` (default off; 16384 architect/coder_escalation, 8192 frontdoor/worker) sent as `reasoning_budget_tokens`. This is the runtime, reversible analogue of s1-style forcing, with no weight edit.
- Prompt-injection side: `harness-program.md` has CT-12 / CT-12.3 control-token neutralisation. It addresses token *spellings* in text and does nothing against a W_E graft.
- `engineering-hygiene-backlog.md`: nothing bearing beyond receipt hashing.

## Derived-actionables ledger
| ID | Action | Owner | Posture / reason |
|---|---|---|---|
| D03-A1 | Add `st_ctime_ns` to the fingerprint (or full re-hash for community GGUFs); test same-size in-place patch + mtime restore | stack-lifecycle-program.md (model-artifact-integrity) | actionable: cheap, closes a gap visible in code |
| D03-A2 | In gguf_security_gate `--base` mode, diff control-token and role rows of `output.weight`/`token_embd.weight`; reimplement, do not copy AGPL code | same | actionable: with a base, exact comparison beats heuristics |
| D03-A3 | Soft exit-bias vs `reasoning_budget_tokens` A/B on a thinking role, with native Think-OFF as an arm | context-and-token-economy.md (per-request-reasoning-budget) | monitor: only if budget truncation is shown to cost accuracy |
| D03-A4 | Weight-baked `</think>`/EOS/tool-row edits or Control-Orth on production GGUFs | — | decline: changes pinned weights, narrow cliffed window, runtime controls exist |
| D03-A5 | Adopt the base-free heuristic auditor as a gate | — | decline as gate: held-out FP and white-box evasion; A2 is stronger where a base exists |

## Dive-surfaced sources
| URL | Settles | Bears on | Recommendation |
|---|---|---|---|
| https://raw.githubusercontent.com/elder-plinius/OBLITERATUS/871d904d97987719ebcbcd752eafb138ee683651/paper/control-boundary-lexotomy/paper.tex | Anchorable text of the paper | intake-3878 | ingest-and-dive (already read; companion entry ready) |
| https://github.com/elder-plinius/OBLITERATUS/blob/871d904d97987719ebcbcd752eafb138ee683651/obliteratus/gguf_cot_knob.py | What the auditor/patcher really does | intake-3878 | decline: covered here; no separate entry needed |

Re-encounter intake-116: the repo now also carries GGUF row-patch/audit tooling and two vocab-surgery papers; its "relevance: none" no longer fits the defensive supply-chain angle.

Artifact audit: clean
