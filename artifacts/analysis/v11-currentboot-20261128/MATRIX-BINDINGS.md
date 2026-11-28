# Experimental serving matrix bindings

The serving matrix controller landed on Research main at `a1cc85933c4c4e4c8d8fd2157087c3c2bb553e51`. The merge tree equals reviewed source `c252a68123a1db50451f6aea08fdc6ee95d43e79`. All 24 focused fixtures passed. The corrected plan covers 99 cells per v10, C21 and C22 comparison arm, 25 np1 v10 A/A cells and up to 40 separately scheduled A3B GPU resolution visits. The revised planning prior is 46.51 hours. [Research PR #2](https://github.com/pestopoppa/epyc-inference-research/pull/2)

Both full-kernel alternatives are staged under `/mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/bindings/`. They differ in the candidate CPU and GPU stores and their content manifests. Both use the same incumbent controls, role placement, argv, environment, corpus and draft vocabulary file. The file for each alternative is `candidate-binding.json` in its respective directory.

| Alternative | Candidate commit and build source | CPU and GPU suffix | Binding SHA-256 |
|---|---|---|---|
| `retained-c22` | `b1e1864cb6e9f8a012b0be422e6c72ab477ded62`; compiled source `ce6fcbbde1ee58f165283fbfe74910f47bb2efba` has the identical tree | `20261126-ce6fcbbde-c22-composite` | `8b6ca47927191d834eac5274d4815f02633f83990a34cf7b305f98cbf2789062` |
| `c22-plus-n10` | `21dee95ae1136f2e797dba329c52358e511991e2`; both builds use that full source | `20261128-21dee95ae-c22-n10` | `bb0e1aba93fab5f927d1c7677c872eee58fc6d1880728ed06c7919b8aaf5de4b` |

The local CPU and GPU build identities and checksum manifests matched their filed copies for both alternatives. The packet records the exact manifest hashes, per-role settings and Q38FN input pins. Its source seal is `9ef4c9bd0404504c6d63f36d8ee940b40cef323b91db432fe38084a8a1eac2bb`; its validation transcript is `dfcc8b5997b58ec50b8b9a5ec7ce30479467b01d8ce21ea3742b8384fb878b6e`. The launch driver rechecks model content before native timing. [Signed C22 receipt](../../operator/ratify_c22_champion_20261126.json) · [N10 build packet](../mmid-n10-c22-20261128/README.md)

The q2 host-depth row is a separate CPU recipe on experimental source `7816502dc438e7236bc77a0c09b790ebb0f7a140`. Both matrix candidates lack its `LLAMA_KV_PREV_FAST` implementation. A future fold would produce a third candidate that needs a fresh combined build and identity. The two graded A3B cases use C22 chat rendering. The matrix sends raw token IDs to `/completion`, so the preservation setting does not affect the signed corpus or matrix input recipe. [Host-depth boundary](../v11-campaign-checks-20261128/host-depth/pause-boundary.json) · [Graded preservation protocol](../ap-w66-preserve-quality-20261128/protocol.json)

The deployed Q38FN C22 preview rehearsal reached one refusal for the proposed `v11-` row prefix. Rowflow requires a runtime release record that the C22 champion signature does not supply. The packet contains an unexecuted operator-only command for each concrete alternative. Its scope covers the six named matrix row families and suffixed continuations. The preview created no publication or grant. The current-boot instruction still leaves the normal aged-host qualification preflight unmet. [Current-boot authorization](AUTHORIZATION.json)

Next: the campaign owner records the full candidate selection after the N10 and A3B decisions, then applies only the relevant scope and obtains its runtime prefix release if needed.
