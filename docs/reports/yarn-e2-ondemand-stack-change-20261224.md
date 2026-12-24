# YARN-E2 — on-demand long-context stack-change package (filed 2026-12-24, Wave-9B Track 2)
Status: PACKAGE FILED, NOT SIGNED. Nothing in any repo or the live stack was changed. Sources read-only under /mnt/raid0/llm/views/.

## 1. Current-stack reconciliation (2026-12-24)
| Model | Evidence | Long-context state |
|---|---|---|
| Qwen4-35B-A3B Q4_K_M (:8070, ctx_max 1048576, model_descriptors.yaml:380) | `epyc-inference-research-main/data/2026-12-12/QSA-1M-NIAH-CERT-MI210.json`, 1x MI210, `-c 1048576 -np 1 -ctk q8_0 -ctv q4_0 -ub 2048` | NATIVE, no YaRN: NIAH 9/9 exact (256K/512K/1M x 10/50/90%). Decode 111-116 / 103-109 / 89-98 tok/s; prefill ~2240 / ~1470 / ~906 tok/s; peak VRAM 62187 MiB. |
| same, 2M | same file `launch_b_*` + `QSA-2M-VRAM-FIX-MI210-CERTIFIED.json` | `-c 2097152` loads (62605 MiB) but the server caps n_ctx_slot at n_ctx_train 1048576; a 1.5M-token request got a clean HTTP 400. So "2M" certifies load/VRAM, NOT 2M retrieval. Do not claim 2M serving. |
| Qwen3.8-27B Q8_0 (:8083, DFlash2 drafter, deployed n_ctx 196608 per model_registry.yaml:7814) | E1 2026-10-04 (long-context-program.md:7-11) | YaRN f2 (524,288) np=1: quality PASS to 500K, memory FAIL (A1 63.9 GiB vs <=55). Measured decode 17/12/7 tok/s at 128K/240K/500K; attention KV reads ~10% of HBM (park note, long-context-program.md:115). |
| Qwen3.8-Flash-Next (EXL3 3.05bpw; UD-IQ4_XS on :8074 in older rows) | model_descriptors.yaml:247 ctx_max 262144; `YARN-FN-0-Q38FN-EXL3-262K-MI210.json` | native 262144, `-c 262144`, 64K decode ~44-46 tok/s; no YaRN needed to 262K. |
| DeepSeek-V4.1-Flash-1214 (architect_general, CPU) | model_descriptors.yaml:29 ctx_max 1048576 | native 1M declared; CPU server, no YaRN path. Not a swap candidate. |
Reconciliation: the >262K need is already met natively by Qwen4-35B-A3B (1M certified, 5-13x faster decode than the 27B YaRN profile). The 27B f2 mode only adds value if the task requires 27B-specific quality at 262K-524K. The 2026-11-07 park (re-open when C8 long-context decode/verify fix lands) is PRESERVED; this package does not lift it.
Caveats: (a) park-note memo `/mnt/raid0/llm/tmp/inf22-strategy-memo-20261107/MEMO.md` and E1 scratch `/mnt/raid0/llm/tmp/yarn-e1-20261004/` do NOT exist on disk now; 17/12/7 and 63.9 GiB are taken from the handoff text only. No yarn_e1 receipt was found under epyc-inference-research-main/data. (b) No Qwen3.8-27B entry in model_descriptors.yaml (only ctx_max 262144 at :89/:247 and 1048576 at :29/:380 exist); the 27B's ctx_max in compiled stack priors is unverified here.

## 2. Swap and wait-queue policy
- Trigger: explicit operator/request-tagged long-document job >196608 tokens that must run on the 27B. Otherwise route to Qwen4-35B-A3B (native 1M) with no swap.
- Swap: drain (never force; per feedback_preempt_by_drain) :8083, relaunch 27B `-np 1 --rope-scaling yarn --rope-scale 2 --yarn-orig-ctx 262144 -c 524288`, K q8_0, drafter state per §4. Peak ~63.9 GiB means the MI210 is exclusive: every role on the card waits (coder_escalation / ingest_long_context aliases on :8083, and any co-resident GPU process, notably :8070 per launch_manifest.yaml:1050 co-location, TO VERIFY at sign time). They queue in the orchestrator admission queue; CPU roles (architect_general, :8074) are unaffected.
- Wait bound: operator sets a max wait; if the swap exceeds it, rollback.
- Rollback: relaunch the pinned production 27B profile from launch_manifest.yaml (lines ~2860-2905 / 3538-3576, `-c 196608`, DFlash2 drafter) via the orchestrator stack tooling, then verify /props n_ctx and one canary request. Revert any context_limits change (§3) in the same step.
- Zero mutation to live production before the signature in §5; this document is the only artifact.

## 3. Exact diff spec: epyc-orchestrator src/backends/context_limits.py (verified)
Current: `capped_n_ctx` lines 157-160 (`min(int(n_ctx), cap) if cap else int(n_ctx)`); `request_cap = _positive_int(registry.get("ctx_max"))` line 208; cap used at 221-222 (unified/split expectations), 237 (clamped_pool), 242 (`per_request_n_ctx=capped_n_ctx(n_ctx, request_cap)`); `registry_facts_by_port` 254, `ctx_max` read line 284 from `model.ctx_max`.
Proposed (no code applied):
- Add optional registry fact `ctx_max_extended` (int) emitted by registry_facts_by_port next to line 284 (`model.get("ctx_max_extended")`, from stack priors, set only while the f2 profile is the declared serving profile).
- Line 208: `request_cap = _positive_int(registry.get("ctx_max_extended") or registry.get("ctx_max"))`. Lines 221/222/237/242 unchanged (they already consume request_cap).
- Safety: extended cap applies only if live /props n_ctx (line 201-203) >= extended value, i.e. min(n_ctx, cap) still binds to the real server slot; a non-YaRN server therefore still caps at 262144 and the v10 clamp logic (docstring lines 29-45) is untouched.
- Tests: extend the existing context_limits tests with (a) f2 server n_ctx 524288 + ctx_max_extended 524288 -> per_request 524288; (b) stock server n_ctx 524288 clamped to 262144 -> 262144; (c) rollback (no extended fact) -> 262144. Line numbers re-verify at apply time (file may drift).

## 4. Inertness contract + DFlash2 gate
- Contract (folded 2026-12-03, long-context-program.md:108): static YaRN is forbidden in the production profile. Static x2 measured 1.3% depth-0 / 7.6% @34K decode cost, MTP acceptance 53->48%, 7/20 greedy divergences (divergence alone is not a regression per operator 2026-10-22; quality is judged by YARN-AGG-1(i)). The mode ships ONLY as a separate on-demand profile (np=1 f2), active solely when swapped in; the default 196608/262144 profile stays unscaled. Any promotion to always-on requires dynamic/per-request YaRN or DCA (YARN-DCA/-E1 still open) with zero native-window regression.
- Gate (mandatory, blocks signature->serving): measure DFlash2 acceptance under YaRN f2 as its own row: Qwen3.8-27B-Q8_0 + Qwen3.8-27B-DFlash2-Q8_0, np=1, depths 32K/128K/240K/500K, n >= 5 prompts each, report acceptance rate, decode tok/s with and without drafter (state threads/np/ctx/KV type). Keep the drafter only if drafter-on decode > drafter-off at the same depth AND acceptance is not below the unscaled-baseline minus the A/A noise floor; else launch drafter-off. No measurement exists today.

## 5. Sign-off block (ONE signature)
Operator signs once to: [ ] accept swap/wait policy §2, [ ] accept context_limits diff §3, [ ] accept contract+gate §4, [ ] UNPARK C8-dependent mode (park of 2026-11-07).
Signature: ______________________  Date: __________
