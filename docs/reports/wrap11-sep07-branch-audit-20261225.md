# WRAP-11 September 7 branch audit

September 7 cohort — **21 bundled, 0 merged into v14 by ancestry, 0 absent locally, 21 with live exact-tip remote matches**. Ancestry tests use commit identity. Remote matches use live `ls-remote --heads` and exact tip equality, including publication under a different name. Successful remote probes were `llama.cpp/fork`, `llama.cpp/origin`, `llama.cpp-cpu-fusion-20260829/fork`, `llama.cpp-deepseek-v4/origin`, `llama.cpp-dflash/fork`, `llama.cpp-dflash/origin`, `llama.cpp-experimental/fork`, `llama.cpp-experimental/origin`, `llama.cpp-experimental-27bgpu-b0ba1d427-20261006/fork`, `llama.cpp-experimental-27bgpu-b0ba1d427-20261006/origin`, `llama.cpp-experimental-determ-20261122/fork`, `llama.cpp-experimental-determ-20261122/origin`, `llama.cpp-experimental-dtree-devaccept-20261123/fork`, `llama.cpp-experimental-dtree-devaccept-20261123/origin`, `llama.cpp-experimental-q38fn-20261004/fork`, `llama.cpp-experimental-q38fn-20261004/origin`, `llama.cpp-omni-experimental/origin`, `llama.cpp-wt-ea-pool-20261121/fork`, `llama.cpp-wt-ea-pool-20261121/origin`, `llama.cpp-wt-w1-sparsefa-20261119/fork`, `llama.cpp-wt-w1-sparsefa-20261119/origin`. Failed probes were `llama.cpp-cpu-fusion-20260829/origin` (128). Failed probes leave those endpoints unverified.

The [September audit](../../progress/2026-09/2026-09-07-inf70-audit.md#branch-publication) and [archived handoff](../../handoffs/archived/2026-11-pre-reset/cpu-decode-roofline-program.md) give the totals. The [December pipeline note](../../progress/2026-12/2026-12-04-antigravity-cpu-v12-wave2-wave3-pipeline.md) records the NTA cherry-pick. The names were reconstructed from surviving branch reflogs at `2026-09-07T19:25:32Z`, the author timestamp of audit commit `8e17643f7`. The snapshot reconciles to 44 branch refs, including 23 refs contained in champion3 (counting champion3 itself) and 21 refs outside its history. The [September 14 follow-up](../../progress/2026-09/2026-09-14-noninf-backlog-followups.md) calls `inf70/retest1-fix1` one of the 21. Its branch creation reflog is dated September 8, so it appears in the supplemental table.

- champion3 `9c4f73e2965ff347593ef335d52aea585af92106` resolves in `llama.cpp`, `llama.cpp-cpu-fusion-20260829`, `llama.cpp-dflash`, `llama.cpp-experimental`, `llama.cpp-experimental-27bgpu-b0ba1d427-20261006`, `llama.cpp-experimental-determ-20261122`, `llama.cpp-experimental-dtree-devaccept-20261123`, `llama.cpp-experimental-q38fn-20261004`, `llama.cpp-wt-ea-pool-20261121`, `llama.cpp-wt-w1-sparsefa-20261119`.
- v14 `3be46ad2aeaff3f2907535607935b1ed50b7249c` resolves in `llama.cpp`, `llama.cpp-cpu-fusion-20260829`, `llama.cpp-dflash`, `llama.cpp-experimental`, `llama.cpp-experimental-27bgpu-b0ba1d427-20261006`, `llama.cpp-experimental-determ-20261122`, `llama.cpp-experimental-dtree-devaccept-20261123`, `llama.cpp-experimental-q38fn-20261004`, `llama.cpp-wt-ea-pool-20261121`, `llama.cpp-wt-w1-sparsefa-20261119`.

## September 7 cohort

| Branch | Sep 7 tip | Local tip | Clone | In champion3 | In v14 | Live exact-tip remote heads | Status | Bundle |
|---|---|---|---|---|---|---|---|---|
| inf70/b3 | dd27ec3bb5b140c5316b0f500d637a91716c03b9 | dd27ec3bb5b140c5316b0f500d637a91716c03b9 | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-b3 | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/b4 | 49a1255042ae1086617c59ce9d1041e36f24db0f | 49a1255042ae1086617c59ce9d1041e36f24db0f | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-b4 | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/b4r2 | a0907a8bcf76ba75a0882c909cf6351fd731b328 | a0907a8bcf76ba75a0882c909cf6351fd731b328 | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-b4r2 | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/batch-envelope | 332f9ef561d72950a2160272657c2947495ac2f9 | 332f9ef561d72950a2160272657c2947495ac2f9 | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-batch-envelope | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/be2-fa | 40f8d266098d8f019d27b76874cb3ced7ffec628 | 40f8d266098d8f019d27b76874cb3ced7ffec628 | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-be2-fa | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/be3-dsa | 1aceb684b8d8128a953c03a9f7ff0b92d1e7e361 | 1aceb684b8d8128a953c03a9f7ff0b92d1e7e361 | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-be3-dsa | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/d1 | 1ba448e7436dc65ce51c568b8b61c497cf08b3b7 | 1ba448e7436dc65ce51c568b8b61c497cf08b3b7 | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-d1 | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/d6 | 445565223e66c99128e2d8a6d7d5ce1bf033e780 | 445565223e66c99128e2d8a6d7d5ce1bf033e780 | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-d6 | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/fused | 06f9162247a47c752be67272b8df9c29a4f5bdab | 06f9162247a47c752be67272b8df9c29a4f5bdab | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-fused | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/harness1 | eae02f2dc6c8b4dc74a4dae4822ff4a1351c412e | eae02f2dc6c8b4dc74a4dae4822ff4a1351c412e | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-harness1 | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/mtp | 5497d78643b8912eb485eadfa9b3f88093f5564b | 5497d78643b8912eb485eadfa9b3f88093f5564b | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-mtp | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/mtp-27941 | 7ab0a0fe4bcaed9214f7b13e3b00da80f2fe1fc2 | 7ab0a0fe4bcaed9214f7b13e3b00da80f2fe1fc2 | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-mtp-27941 | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/mtp-exact | e7fc501c21735ab578c778fe935e2178ac789d21 | e7fc501c21735ab578c778fe935e2178ac789d21 | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-mtp-exact | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/mtp-tip | 08f087e87a356e7bf41da8c57e957a219750d33b | 08f087e87a356e7bf41da8c57e957a219750d33b | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-mtp-tip | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/prof | 7c1850a2dae9f5dadd26c34a0ddebcebff4b968d | 7c1850a2dae9f5dadd26c34a0ddebcebff4b968d | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-prof | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/sync12 | f5908e76ce42f8e5a57fb2bbbf9d18888f5840fa | f5908e76ce42f8e5a57fb2bbbf9d18888f5840fa | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-sync12 | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/sync14 | f91c49a9ea8d58101d2945bc1036af3f6f96f6f1 | f91c49a9ea8d58101d2945bc1036af3f6f96f6f1 | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-sync14 | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/sync16 | 6d8592fb829621d9e650e0ad973b756c1e7400a6 | 6d8592fb829621d9e650e0ad973b756c1e7400a6 | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-sync16 | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/sync17 | 10ff9be0d00c528bbfea4f32fc862ffd4399c6f3 | 10ff9be0d00c528bbfea4f32fc862ffd4399c6f3 | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-sync17 | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/sync3 | 00d79415a0e49d49c4f77b0df41b52639a3ca04a | 00d79415a0e49d49c4f77b0df41b52639a3ca04a | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-sync3 | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |
| inf70/sync4 | eeecb3745a71bbb5c1e976ffd4e0705775562428 | eeecb3745a71bbb5c1e976ffd4e0705775562428 | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-sync4 | PUSHED_REMOTE | llama.cpp-cpu-fusion-20260829.bundle |

## Other local INF-70 refs

| Branch | Sep 7 tip | Local tip | Clone | In champion3 | In v14 | Live exact-tip remote heads | Status | Bundle |
|---|---|---|---|---|---|---|---|---|
| inf70/b10 | — | c51e4dabf9268d43f243b230cf59ca0482f2a282 | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-b10, fork/experimental-inf70-b7-ple, fork/experimental-inf70-speed-claim | SUPERSEDED_IN_V14 | — |
| inf70/b12-census-preserve | — | 8d717535af3ef4b62f3a1e71fcd2aa6940384336 | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-b12-census-preserve | PUSHED_REMOTE | — |
| inf70/b3k | — | 5eb7d5f05cd353c719ac10919374aeca3a7368eb | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-b3k | SUPERSEDED_IN_V14 | — |
| inf70/b7-ple | — | c51e4dabf9268d43f243b230cf59ca0482f2a282 | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-b10, fork/experimental-inf70-b7-ple, fork/experimental-inf70-speed-claim | SUPERSEDED_IN_V14 | — |
| inf70/be1-ship | — | db6b715c98ea49f4dec5d3cf98a8783537b8b6ff | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-be1-ship | SUPERSEDED_IN_V14 | — |
| inf70/champ2 | — | df0f37c622f2387a88da24420e8cf9cc07711461 | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-champ2 | SUPERSEDED_IN_V14 | — |
| inf70/champion | — | 6f032c48db14e43f53a636df3ac02f97844181bd | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-champion | SUPERSEDED_IN_V14 | — |
| inf70/champion2 | — | 578cb6cc339342aff804ea086cf5a71dbf189268 | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-champion2 | SUPERSEDED_IN_V14 | — |
| inf70/champion3 | — | 9c4f73e2965ff347593ef335d52aea585af92106 | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-champion3 | SUPERSEDED_IN_V14 | — |
| inf70/d6place | — | 29a5857ac1d1885afcb18d408e0629bb5ac546ec | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-d6place | SUPERSEDED_IN_V14 | — |
| inf70/d7a-default | — | 3026caac403a316d82444b4ff27eb1575342800f | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-d7a-default | SUPERSEDED_IN_V14 | — |
| inf70/d8 | — | e9d9d288acb5509510343475526707cf4e36ed7a | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-d8 | SUPERSEDED_IN_V14 | — |
| inf70/fold-candidate-20260908 | — | ef81196d5bdd4190b46dff4ae7eecc333a46c8ce | llama.cpp-cpu-fusion-20260829 | No | Yes | fork/ak/champion/llama-cpp-0db32c06e3e5, fork/experimental-inf70-fold-candidate-20260908 | SUPERSEDED_IN_V14 | — |
| inf70/gdn-rowexact | — | aa2aef96978eb5354599e98ac0fc1c2390d686e9 | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-gdn-rowexact | SUPERSEDED_IN_V14 | — |
| inf70/merge1 | — | 13907877d3a91c03da6e85457ca910ecf96e29c1 | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-exp-cpu-fusion-qwen4exp-20260829, fork/experimental-inf70-merge1 | SUPERSEDED_IN_V14 | — |
| inf70/merge1-sync2-nocolsplit | — | 1402d348b585915118d02d606a0ea3b32bf14bc9 | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-merge1-sync2-nocolsplit | SUPERSEDED_IN_V14 | — |
| inf70/mtp-tip2 | — | 540b1e69742bcff245cc5eb903acc9aae70f02fa | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-mtp-tip2 | SUPERSEDED_IN_V14 | — |
| inf70/retest1-fix1 | — | 2516c9807b8a92d472c8e75a0a1ce8558d2e34a7 | llama.cpp-cpu-fusion-20260829 | No | No | — | UNIQUE_UNMERGED | — |
| inf70/speed-claim | — | c51e4dabf9268d43f243b230cf59ca0482f2a282 | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-b10, fork/experimental-inf70-b7-ple, fork/experimental-inf70-speed-claim | SUPERSEDED_IN_V14 | — |
| inf70/sync1 | — | 5602d18d3249ad2696974c053dfbe8269e141b3b | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-sync1 | PUSHED_REMOTE | — |
| inf70/sync10 | — | 086b5b9c96ff38c90b8efc2b236fa0524bb3015b | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-sync10 | SUPERSEDED_IN_V14 | — |
| inf70/sync15 | — | 56fe8ef0ad3c4bd802beaf236f5f67ed24737f29 | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-sync15 | SUPERSEDED_IN_V14 | — |
| inf70/sync17-census | — | 14b75f75839946e136c075275a1c4eb4f2f7ab86 | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-sync17-census | PUSHED_REMOTE | — |
| inf70/sync17-fix2 | — | 67dcb1fa8f419a072953ab640a1c9f355d435daa | llama.cpp-cpu-fusion-20260829 | No | No | fork/experimental-inf70-sync17-fix2 | PUSHED_REMOTE | — |
| inf70/sync2 | — | 20db1a5ab91312b4a814442a13c6d3ff745da899 | llama.cpp-cpu-fusion-20260829 | Yes | Yes | fork/experimental-inf70-sync2 | SUPERSEDED_IN_V14 | — |

## Verified archive

- `/mnt/raid0/llm/archive/wrap11-sep07-branches-20261225/llama.cpp-cpu-fusion-20260829.bundle`
- Bundle SHA-256 `aade8c1de7cd255f48a8d6a12bdfd64e0420a6501f541ea93222dde6e1bd5711`
- `git bundle verify` PASS with complete history. `git bundle list-heads` matched all 21 expected refs and exact tips.
- `/mnt/raid0/llm/archive/wrap11-sep07-branches-20261225/SHA256SUMS` SHA-256 `7e899dd41a71e16de8fb6831d8d6d23a7f1fe7632fe536551f4181f2c87a3efb`. `sha256sum -c SHA256SUMS` passed for the bundle and manifest.

## v14.1 protected-branch exclusions

`d09dcd78b`, `6d5698f0d`, `16004cf6d`, `42667572c`, `1435a4ceb`, `e630f2516`, `28b4bb2f4`, `f8a8d0b0f`. All active s1/s2/v14/v13/v11 branches remain outside the command's literal September cohort allowlist.

After cutover and operator approval, run the following only with the historical sibling quiescent and its refs and worktrees under exclusive maintenance. It verifies the archive, checks the allowlist count and exact current tips, explicitly rejects each protected SHA prefix, then uses Git's checked-out branch protection. The primary clone is outside its scope.

```bash
nice -n 19 taskset -c 22-23 bash -euo pipefail <<'PRUNE'
repo=/mnt/raid0/llm/llama.cpp-cpu-fusion-20260829
archive=/mnt/raid0/llm/archive/wrap11-sep07-branches-20261225
cd "$archive"
printf '%s  %s\n' '7e899dd41a71e16de8fb6831d8d6d23a7f1fe7632fe536551f4181f2c87a3efb' SHA256SUMS | sha256sum -c -
sha256sum -c SHA256SUMS
git -C "$repo" bundle verify "$archive/llama.cpp-cpu-fusion-20260829.bundle"
heads=$(git -C "$repo" bundle list-heads "$archive/llama.cpp-cpu-fusion-20260829.bundle")
branches=()
while read -r expected ref; do
    [[ "$ref" == refs/heads/inf70/* ]]
    current=$(git -C "$repo" rev-parse --verify "$ref")
    [[ "$current" == "$expected" ]]
    case "$current" in
      d09dcd78b*|6d5698f0d*|16004cf6d*|42667572c*|1435a4ceb*|e630f2516*|28b4bb2f4*|f8a8d0b0f*) exit 1 ;;
    esac
    branches+=("${ref#refs/heads/}")
done <<< "$heads"
[[ ${#branches[@]} -eq 21 ]]
git -C "$repo" branch -D -- "${branches[@]}"
PRUNE
```

Next: Operator may authorize cleanup after cutover.
