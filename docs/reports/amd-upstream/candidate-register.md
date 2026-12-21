# Shared upstream candidate register: llama.cpp and AITER (INF-88 L295)

**Dated:** 2026-12-21. Consolidates, without re-measuring, [`contribution-ledger.md`](contribution-ledger.md), [`gpu-candidates.md`](gpu-candidates.md), [`cpu-candidates.md`](cpu-candidates.md) and [`library-runtime-scout.md`](library-runtime-scout.md). Fork reference tags: `v13.1@b50185a54`; evidence repo `EIR@4c4245c55` (= `/mnt/raid0/llm/epyc-inference-research`, receipts under `data/amd-up4-20261204/`). No live GitHub check was made: every "duplicate check" is `external-maintainer-check-required` / open pre-PR gate.

Licence note: llama.cpp is MIT; fork code is own-author MIT-compatible unless stated. AITER licence not reviewed here (`UNVERIFIED`).

**Receipt SHA** = git blob prefix of the receipt, as recorded in the ledger. `none` = no raw receipt exists; evidence is a commit message.

| ID | Target | Candidate | Disposition | Provenance | Licence | Receipt SHA | Gate that blocks filing |
|---|---|---|---|---|---|---|---|
| G1 | llama.cpp | Q8_0 `SET_ROWS` 32-lane kernel (`97873eae1`, `set-rows.cu` hunk), gated `<=6144` blocks | **selected, seq 1**; not draft-ready | own code, audit PASS (`amd_up4_provenance_audit.json`) | MIT-compatible | `c76466bc791d` (ABBA), `3ec37cf5a9d0` (audit), `37ccf08e6920` (78-shape), `35fec40598e8` (gated diff), `8dec0a1be84d` (summary); added by `EIR@4c4245c55`/`59dfe3018`/`d147772cc` | upstream >=6.3 build + `test-backend-ops -o SET_ROWS`; full-receipt crossover; `ggml_cuda_shfl_xor` port; open PR search; independent review |
| G2 | llama.cpp | multi-WG float4 `ARGMAX` (`d3c836d57`+`932491382`) | needs-evidence | own code | MIT-compatible | none (101.9->12.8 us in prose only, unreconciled) | rebase on #33974; large-row tests; CUDA untested |
| G3 | llama.cpp | M=1 wave64 GEMV (`mmvf.cu` of `a8ca0cc48`) | needs-evidence | own code | MIT-compatible | none (17.82->14.40 ms in commit message) | overlap with #33953; hand re-port; paired A/B |
| C1 | llama.cpp (CPU) | AVX-512 `quantize_row_q8_K` (`56fe8ef0a` + `93f975c87` hunk) | needs-evidence | attribution review **open** (carrier commits touch IQK files) | pending review | none (12.27->1.96 us in commit message, pre-reset) | re-implement w/o GCC fp-contract attribute; bit-exact test; fresh A/B |
| C2 | llama.cpp (CPU) | radix `ARGSORT` router rows (`9cb1c3d61` slice) | needs-evidence | own code | MIT-compatible | none (bundle receipt only) | isolated microbench; tie-order |
| C3 | llama.cpp (CPU) | parallel radix `TOP_K` (`7a9293152`) | needs-evidence | own code | MIT-compatible | file `S2-WAVE8-Q38FN-48T-NODES23.json`, +9.51% n=2/arm; parity hashes are of empty input | clean A/B with real parity |
| C4 | llama.cpp (CPU) | AVX-512 `tanh` (`87abdb232` slice) | discover (reserve) | own code | MIT-compatible | none | any isolated evidence |
| X1 | llama.cpp (comment) | MI210 confirmation of upstream #32867 DPP prefix sum | comment draft saved; not our code | upstream mechanism | n/a | `wave34_1_dpp_cumsum_and_kld_gate_20261207.json` (`58af7ec12`) | operator approval; disclose ROCm 6.2.x/fork build |
| B1 | llama.cpp (bug) | K-shift H2/H3 correctness | draft for operator review | operator rewrites own words | n/a | `KSHIFT-H1-H3-MODEL-VERIFY-W37.json` (`EIR@9556d2532`) | clean-upstream repro |
| A1 | AITER | gfx90a support/semantic-mapping issue (see [`aiter-issue-draft.md`](aiter-issue-draft.md)) | **draft, questions only; no operator selected**, seq 2 | not reviewed; `3d9acf320` `.co` binaries are NOT a contribution | AITER licence unreviewed | scratch-only INF-06 row `ak-asm-aiter-vs-c12-timing-20261117-r2` (no durable blob) | durable re-measure; pinned AITER SHA; external duplicate check; G1 public first |
| L1 | CK/hipBLASLt/rocm-systems/Triton/vLLM/ZenDNN | none | not applicable | n/a | n/a | n/a | only if a root cause routes there |
| R1 | rocBLAS | 13 exact-key Tensile overrides (`dad79160d`) | rejected (version-specific) | own code | n/a | none | standalone repro on current ROCm |

Dispositions follow the ledger; nothing here upgrades a candidate. Seq order: 1 llama.cpp PR (G1), 2 AITER issue, 3 `ai_dev_program` brief, 4 hardware ask, 5 article.
