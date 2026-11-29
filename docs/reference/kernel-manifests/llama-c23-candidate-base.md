# Provisional C23 experimental base

Registered on 2026-11-29 for the kernel owner to stack further tested changes. The base is `5b1b1b733334e7ec703672b38d0ee085cd6f21b0`, tree `678fed8be18f36612512516cd2194dd20626e4a2`. `refs/heads/llama.cpp-experimental-c23-candidate-20261129` is the local stacking branch. Its initial commit is already published on `fork/llama.cpp-experimental-c22-n10-mtp-coldreset-20261129`. Use the exact commit for reproduction and advance the stacking branch only after reviewing a proposed fold. The [signed C22 ratification](../../../artifacts/operator/ratify_c22_champion_20261126.json) still names `b1e1864cb6e9f8a012b0be422e6c72ab477ded62`, whose tree equals built C22 source `ce6fcbbde1ee58f165283fbfe74910f47bb2efba`. Production remains v10 at `ffc1bac82eeca6f9099e1ccd9ba49703c460a115`.

## Build custody

Both stores under `/mnt/raid0/llm/kernels/builds/` identify the exact C23 base commit and tree in `BUILD-IDENTITY.json`. The retained full manifest and ggml linkage checks passed on CPU and HIP. [Build receipts](../../../artifacts/analysis/v11-currentboot-20261128/joint-coldreset-r4/build/)

| Backend | Store directory | `BUILD-IDENTITY.json` SHA-256 | `SHA256SUMS` SHA-256 | `bin/llama-server` SHA-256 |
|---|---|---|---|---|
| CPU | `cpu-20261129-5b1b1b733-c22-n10-mtp-coldreset` | `206eb947c176081d003022497ed3665b97c93b36a0d538509a32c220f4e0e1b4` | `faea1aba52838520f37d10952468cf2168744d655aeb9561c58c6eb437c81e59` | `29f14a7ca8bf829828c4df74ca165e7e01a658d5c2ecf40ae6afbce5009a1382` |
| HIP | `gpu-20261129-5b1b1b733-c22-n10-mtp-coldreset` | `e87265b1409e8bb28eb1b90799898e36a5412ba31ee2bb5942f01726399167da` | `d74d9b727ad41759af3a222542d64b899ee429a80aa73f92f65e3371ab67c329` | `b8fdb802d044a908b7832a1df87ef4428c69520a5b27156a706b3080c1539f2e` |

Verify the registered starting tree without a checkout or build.

```bash
git -C /workspace/repos/epyc-llama cat-file -e '5b1b1b733334e7ec703672b38d0ee085cd6f21b0^{commit}' && test "$(git -C /workspace/repos/epyc-llama rev-parse '5b1b1b733334e7ec703672b38d0ee085cd6f21b0^{tree}')" = 678fed8be18f36612512516cd2194dd20626e4a2
```

For artifact reuse, compare both metadata digests above, verify the selected store with `sha256sum --check --strict SHA256SUMS` from its root, and check ggml linkage with the store-specific `LD_LIBRARY_PATH`.

## Base ledger

| Change | Disposition and evidence | Presence gate for a descendant |
|---|---|---|
| MMID top-10 expert helper `21dee95ae1136f2e797dba329c52358e511991e2` | **Ratified for this exact experimental fold.** ROCm passed 892/892 operator cases, including 26 travelling cases. Both held-out models cleared the ratified 0.003-nat paired excess-KL ceiling. On the MI210 Q38FN hybrid recipe, pp2048 rose 2.96% and helper time fell 62.86%. On November 29 Daniele accepted the paired Annex V §V6 rule for these two models and the aged-boot evidence for this fold. [Operator receipt](../../../artifacts/operator/v11-candidate-decisions-20261129/n10-c22-v6-c23-5b1-20261129.json) Preserve the earlier C21 `FAIL_KLD`. [N10 findings](../../reports/mmid-n10-c22-20261128.md) | Require the source commit or a verified equivalent, both travelling files, and expected `<10>` dispatch on the matched eligible HIP route. The retained conditional evidence is scoped to `21dee95ae` against C22. |
| Draft-MTP cold position-zero predecessor reset `5b1b1b733334e7ec703672b38d0ee085cd6f21b0` | **In the provisional base.** The parent actual packer failed the two cold-position cases. The repaired granular fixture passed 7/7. The travelling test and the selected test slice passed 5/5 on each full backend build. [Source and tests](../../../artifacts/analysis/v11-currentboot-20261128/joint-coldreset-r4/build/SOURCE-PROVENANCE.md) | Require the source commit or a verified equivalent and `test-mtp-input-reset` on the full candidate, covering cold and nonzero continuation in the compiled packer. |
| `LLAMA_KV_PREV_FAST` host-history lookup `9884e9445` | **Excluded.** The frozen actual-C22 carry stopped at `FAIL_DIGEST` after four visits, before a balanced speed result. The separate MTP repair does not resolve the cause of that result. [CPU carry](../../reports/q38fn-host-depth-20261129.md) | Exclude the change from source, including equivalent ports, and omit the environment knob from the selected recipe. |

## Selected qualification recipe

The `43fcf2f47665a408963f78ce42c143577a48465a19b4768693f1f768e28a71f2` binding selects the full base stores. Q38FN CPU joint ON uses Qwen3.8-Flash-Next UD-IQ4_XS with the shared Q8_0 MTP draft at depth 4, split f16 KV, `np=1`, context 262144 and 96 physical CPU workers. The draft window is 4096, sink 64 and minimum position 40000. The 32768-token vocabulary is pinned to `e029ad28371ce7f5c393021bfb4474a65617448ac9fccf37f7c5d86f16ce982b`. The full argv, environment and input pins are in the archived binding. [Selected binding](../../../artifacts/analysis/v11-currentboot-20261128/joint-coldreset-r4/binding/candidate-binding-joint-on.json)

- Joint r4 carried the recipe on two tested long-context tasks. All six visits passed and each task's baseline, joint and repeat streams matched exactly. [Joint r4](../../../artifacts/analysis/v11-currentboot-20261128/joint-coldreset-r4/native-quality/README.md)
- Signed accuracy r5 passed the original 5-point rule. It retained all 790 outcomes with zero technical errors. Nine reference responses and ten candidate responses hit the cap. Common uncapped MMLU-Pro moved −0.518 points (193 items) and GPQA −1.587 points (189 items). The current-boot deviation stays attached to the receipt. [R5 owner verdict](../../../artifacts/analysis/v11-currentboot-20261128/Q38FN-R5-OWNER-VERDICT.json)
- The six serving-matrix packets are source-bound to `43fc`. Daniele released the six experimental families for this binding with VL CPU placement `0-47,96-143` and `interleave=0,1`. Each family proceeds through its ordinary rehearsal and admission checks. [Matrix receipt](../../../artifacts/operator/v11-candidate-decisions-20261129/rowprefix-v11-.json) A later fold that changes the image requires explicit rebinding and fresh evidence under the corresponding gate. [Matrix source audit](../../../artifacts/analysis/v11-currentboot-20261128/MATRIX-43FC-SOURCE-AUDIT.md)

## Additional fold candidates

Add one row and one source commit per feature, with its travelling test, exact parent, evidence, and presence gate. Update the ledger when a fold is accepted, excluded or superseded. A scoped result stays with the image and recipe tested. Review the complete candidate CPU and HIP builds together before presenting any champion decision. [Release manifest rules](README.md)

| Candidate | Current evidence and next presence gate |
|---|---|
| CPU committed post-RoPE key cache | Default-OFF synthetic live-context R2 passed 8/8, including keys/logits and lifecycle at 1/4 workers. Normal-server CPU96 identity now passes6 fixed responses, positive committed reuse/rejection/fresh epoch, with2 carried controls and1 fresh ON arm. Uninstrumented20-visit serving screen completed: deep elapsed OFF/ON0.98975×, 95% interval0.97161–1.01919; no resolved gain and no fold. [Timing](../../../artifacts/analysis/v11-currentboot-20261128/cpu96-cache-serving-timing/README.md). [Server evidence](../../../artifacts/analysis/v11-currentboot-20261128/cpu96-server-cache-native/README.md). [R2 evidence](../../../artifacts/analysis/v11-currentboot-20261128/CPU-QSA-KEY-LIVE-R2.md) |
| CPU prefill score epilogue | **Not folded.** Actual registered callback passes11/11 byte/ordered-ID cases, including96 physical workers and wide queries. Fresh normal-server stock/OFF/ON readiness matches384 IDs and MTP work with24 expected ON routes. The full20-visit cached-suffix panel has descriptive median1.055531× and95% interval0.968047–1.118499×; stock/OFF and OFF/OFF controls exceed the fixed2% limit. TIMING_UNRESOLVED_NO_FOLD; retain the base. [Serving timing](../../../artifacts/analysis/v11-currentboot-20261128/scorer-serving-timing/README.md). [Registered qualifier](../../../artifacts/analysis/v11-currentboot-20261128/scorer-registered-qualifier/README.md). [Serving readiness](../../../artifacts/analysis/v11-currentboot-20261128/scorer-serving-readiness/README.md). |
| GPU direct packed-I8PC-to-F16 conversion | **Not folded.** Default-OFF proposal575dcfce84bd0c4d2fb94023107c38a91fb7b723 passed5 registered native arms including graph replay, existing N2048 and actual640/736 direct calls with unchanged GEMM sequence. Full16-visit serving panel median1.020442×, A/A up to1.087730×; timing and strict quality unresolved. [Full serving result](../../reports/gpu-prefill-e2e-20261129.md). |
| GPU N512 FFN-down solver | **Not folded.** Private default-OFF proposal7c11a6f925529ed450f2d5885478f000bc09499d passed original operator/dispatch controls. Complete12-visit serving panel median0.961513×, A/A up to1.060548×, strict quality unresolved. Retain incumbent dispatch; preserve local1.805× operator result separately. [Serving result](../../reports/gpu-prefill-e2e-20261129.md). |
| GPU RF7 attention | **Not folded.** Full frozen102-occurrence OFF/RF1/PREC0 matrix: controls102/102, PREC0 94/102 at unchanged0.0005 NMSE. Its eight failing headers match full PREC2, with maximum reported NMSE delta3.91e-7. No cause established or speed test earned. Historical eight-case singleton pass remains scoped separately. [Full PREC0 result](../../../artifacts/analysis/v11-currentboot-20261128/rf7-prec0-full-native/README.md). |

Next: the kernel owner stacks only reviewed changes on the experimental branch and records each descendant's own evidence.

