# d04 — AMD ROCm Spec-Decode & Porting Trio: ReWiND / UltraQuant×Spec-Decode / MOAT

- lane_head: b804b1e970e5852ecff83e37da81f34e9f800062
- Intakes: intake-3988 (ReWiND blog), intake-3989 (arXiv:2610.20865v1), intake-3990 (UltraQuant 4-bit KV × spec-decode blog), intake-3991 (MOAT blog)
- Source revisions (fetch_manifest effective_url / sha256):
  - 3988 https://rocm.blogs.amd.com/artificial-intelligence/rewind-spec-dec/README.html (e6c0ac95…dc00a, 2026-12-11)
  - 3989 https://ar5iv.labs.arxiv.org/html/2610.20865v1 (89abcc01…54c8c4; arXiv HTML 404 → ar5iv)
  - 3990 https://rocm.blogs.amd.com/software-tools-optimization/spec-decode-ultraquant/README.html (b6e6028d…39df8, 2026-12-10)
  - 3991 https://rocm.blogs.amd.com/software-tools-optimization/moat-agent-ports/README.html (a3f51cd3…575fd, 2026-12-11)
- Champion reference: v13.1@b50185a54 (`/mnt/raid0/llm/llama.cpp-experimental`, read-only)

## Claim-by-claim audit

| # | Intake | Claim | Status | Evidence |
|---|---|---|---|---|
| 1 | 3988 | Full-prefix drafter does K sequential KV reads/round vs 1 for verify | CONFIRMED | Blog "Why Existing Drafters Struggle": "performs \(K\) sequential reads over a KV cache of length \(N\) every round, while target verification reads that prefix only once" |
| 2 | 3988 | Window + RoPE re-basing; table-end shift ≈0.4% rotary work | CONFIRMED | "adds only about 0.4% rotary work"; appendix δ=P_max−W, W=4096, P_max=1,048,576 |
| 3 | 3988 | Kimi-K3 4M tokens: 2.60× / 1.87× vs 0.40× / 0.06× unwindowed | CONFIRMED (vendor, n=5, bs1 greedy, 8×MI355X TP=8, FP8 KV) | Table 1 |
| 4 | 3988 | Re-basing needed for acceptance | PARTIAL | Fig 4: re-basing 3.22, extended RoPE 3.15, cache-relative 3.07 vs windowed-only 1.14 → the collapse is a *finite cos/sin table* artifact; any scheme preserving relative offsets works |
| 5 | 3988 | Draft KV must stay unquantized for in-place key rotation | CONFIRMED | Appendix: "the draft KV cache must stay unquantized" |
| 6 | 3989 | Target-conditioned drafters see distant context via target hidden states | CONFIRMED | Abstract; §6 feature channel TV 0.22–0.33 |
| 7 | 3989 | Claim is flatness, not multiple; ≤0.16× cost at short length | CONFIRMED | Abstract |
| 8 | 3989 | Holds in batched serving | PARTIAL | §7 Limitations: "batched serving is spot-checked on a single pair, where the ordering … holds at long context but not at short" |
| 9 | 3990 | 4-bit KV needs packed verify (one KV read per tile, width 2–8); one-launch trails FP8 15–19% at C=8–24 | CONFIRMED | Practical Conclusions; Table 2.1 |
| 10 | 3990 | UQ wins only at C=32/40 (MTP +26.6/+46.5%, DSpark +15.5/+56.8%, DFlash2 +5.9/+19.7%) | CONFIRMED w/ caveat | One run per cell; acceptance pinned; DSpark C=40 lead mostly FP8 collapse (+8.4% holding FP8 at C=32) |
| 11 | 3990 | Accuracy unchanged (27B GPQA −0.67..+0.51, GSM8K −0.35..+0.18, 3 seeds) | CONFIRMED | Intro results |
| 12 | 3990 | Hoisting query Walsh-Hadamard rotation out of per-partition work saves ~13% verify (434→390 µs, b6, 98k) | CONFIRMED | ROCm Implementation Observations |
| 13 | 3990 | Verify must be classified decode (spec-as-decode) | CONFIRMED, vLLM-specific | "TurboQuant metadata builder classifies a k-token verify as a prefill" |
| 14 | 3991 | 127 ports pass own tests; 105 on both wave widths + Windows; 38/119 PRs merged | CONFIRMED (self-report) | At a Glance |
| 15 | 3991 | wave64 gate catches most bugs; ballot uint32 cast, shfl width clamp, fp-contract=fast patterns | CONFIRMED | "What the Agents Learned" |
| 16 | 3991 | ~111M tokens, median port ~710k tokens, 1,992 failed builds | CONFIRMED (approximate, lower bound per blog) | Fun Facts |

## Performance principles & hardware applicability vs v13.1@b50185a54

**ReWiND windowing — ALREADY INTEGRATED.** v13.1 DFlash2 drafter is SWA-only by construction: `src/models/dflash.cpp:128-135` (`GGML_ASSERT(hparams.n_swa > 0)`, `LLAMA_SWA_TYPE_STANDARD`, `is_swa_impl[il]=true`, SWA rope base = train base); `common/speculative.cpp:1725-1731` asserts drafter ring `ring_cap >= n_swa + block_size` (DF2-SINGLE-SYNC-RING-1). DSpark41 drafter also uses a window ring fed by target `main_kv` (`src/models/dflash-dspark41.cpp:14,174`). Draft cost therefore does not grow with context on either MI210 or EPYC.

**ReWiND re-basing — NOT APPLICABLE.** grep of `dflash.cpp`/`speculative.cpp` for rebase/rope offset finds no position re-basing; positions are absolute (`speculative.cpp:857` "RoPE at P"). But ggml RoPE computes θ·pos analytically — there is no finite `cos_sin_cache` like vLLM's, so the "windowed-only collapse" never occurs; v13.1 is equivalent to the blog's "extended RoPE" arm (MAL 3.15 ≈ re-basing 3.22). Residual risk is fp32 angle precision at >1M positions, beyond our served 27B contexts. 128K–2M QSA depths: untested on our stack for acceptance flatness → D04-A1 (monitor).

**UltraQuant packed verify — ALREADY INTEGRATED for q8_0, CLOSED for q4_0.** speculative-decoding.md:83-84: the 27B verify uses the gv_fattn GQA-verify kernel natively on q8_0 KV (no F16 conversion, verify never lands in VEC) — i.e. one KV read per tile across the verify width, the same principle UQ needed. q4_0-KV gv_fattn (`5141da459`) was CLOSE_FUTILE at 2.03× off byte floor (autokernel-loop.md:450). MI210 gfx90a has no FP4/FP8 → E2M1/UE8M0 decode would be ALU emulation; UQ's gain only appears at C≥32 with tens-to-hundreds-of-k shared prefixes, outside our np≤4–8 regime. EPYC: KV decode is BW-bound, 4-bit KV halves bytes but CPU spec-decode targets are not long-ctx high-concurrency. Transferable micro-lever: hoisted query Hadamard rotation (v13.1 uses `llama_mul_mat_hadamard` for k_rot, `dflash-dspark41.cpp:204-205`) → D04-A4 audit.

**MOAT** — no performance content. Directly relevant hazard list for our gfx90a wave64 kernel work (MI210 is CDNA2 = wave64). `-ffp-contract=fast` cross-expression FMA matters for our bit-identity gates. Existing checker: AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1 (autokernel-akx-program.md:69) → D04-A7.

## Tier-2b adversarial pass

- All four sources are AMD-authored (ReWiND paper adds one Waterloo co-author). No independent replication; ReWiND blog and paper are the same authors restating the same runs — count as **one** evidence source.
- ReWiND's headline multiples ride on target-only decode collapsing at 4M on MI355X; the paper itself says the claim is *flatness*, not multiple. Single-stream greedy only; batched ordering fails at short ctx (own §7).
- UltraQuant: one run per AgentX cell; acceptance pinned (so it measures kernel/cache cost, not draft quality); per-method PR branches, not comparable across methods. Largest gains are partly FP8 degrading at C=40.
- MOAT figures are self-reported funnel telemetry; no performance claims made.
- Independent first-party evidence that bears: our own gv_fattn q8_0 verify trace (C18) and q4_0 futility close — these confirm the packed-verify principle and refute cheap 4-bit KV on gfx90a.

## Derived-Actionables Ledger

| ID | Intake | Action | Posture | Owner / reason |
|---|---|---|---|---|
| D04-A1 | 3988 | Check DFlash2 acceptance flatness on v13.1 27B at 8k/64k/128K (np=1, np=4) from existing logs; fold into next long-ctx row | monitor | speculative-decoding.md — windowing already present; only the evidence gap remains |
| D04-A2 | 3988 | Port RoPE re-basing into llama.cpp drafters | decline | ggml RoPE is table-free; blog Fig 4 shows equal MAL for true positions |
| D04-A3 | 3989 | Ingest Windowed-MTP (arXiv:2607.21535); check whether our MTP draft path pays full-ctx draft-KV tax | cheap-screen-now | speculative-decoding.md — 3.33× vs 2.87× native MTP at 248k (Qwen3.5-35B-A3B) |
| D04-A4 | 3990 | Read-only audit: is Hadamard/k_rot query rotation done per split-KV partition in gv_fattn verify? If so hoist to one pre-op | cheap-screen-now | autokernel-loop.md — UQ measured ~13% verify time |
| D04-A5 | 3990 | FP4 E2M1 4-bit KV on MI210 | decline | no native FP4 on gfx90a; q4_0 packed verify already futile; gain only at C≥32 |
| D04-A6 | 3990 | Acceptance-pinning note for synthetic-payload replays | knowledge-only | speculative-decoding.md — methodology only |
| D04-A7 | 3991 | Add MOAT wave64 patterns (uint32 ballot cast, over-wide __shfl width, warpSize array bounds, `__HIP_PLATFORM_AMD__` before `hip_runtime.h`, fp-contract=fast vs bit-exact tests) to the wave64 static check | primitive-now | autokernel-akx-program.md — cheap grep rules on existing checker |
| D04-A8 | 3991 | npx-install moat-cuda-to-rocm skill / adopt MOAT pipeline | decline | unpinned third-party install into agent tooling; we port kernels, not projects |

## Dive-Surfaced Sources (observed on disk only)

| URL / ID | What it settles | Bearing | Recommendation |
|---|---|---|---|
| https://github.com/AMD-AGI/ReWiND.git (12_rocm_rewind text) | Exact vLLM patch/tests | 3988 | decline (vLLM-only, mechanism understood) |
| arXiv:2607.21535 Windowed-MTP (ar5iv ref [31]) | Whether native MTP should window shared draft KV | 3989 | ingest-and-dive |
| arXiv:2607.16673 SpecLA (ref [32]) | Spec-decode rollback for linear-attention targets (Qwen3.x GDN hybrids) | 3989 | ingest-and-dive |
| arXiv:2512.02337 SpecPV (ref [29]) | Partial verification at long ctx | 3989 | decline |
| arXiv:2604.09557 SPEED-Bench (ref [1]) | Acceptance pin source | 3990 | decline |
| arXiv:2510.27246 BEAM (ref [30]) | Long-conversation corpus | 3989 | decline |
| arXiv:2503.01840 EAGLE-3; arXiv:2404.06654 RULER | Background | 3989 | decline |

Artifact audit: clean
