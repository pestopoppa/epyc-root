# Q38FN signed accuracy successor

The executable Q2 successor is staged at `/mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/accuracy/ak-c22-prodcfg-quality-q38fn-cpu-20261126-r3`. The deployed Rowflow publication rehearsal passed. The row has not been published or smoked. The predecessor's two witnessed smoke records contain zero native accuracy items. [Stager](stage-q38fn-signed-accuracy.py) · [Job source](q38fn-signed-accuracy.py)

The two arms bind the v10 incumbent and full experimental C22+N10 source `21dee95ae1136f2e797dba329c52358e511991e2` on the `architect_general` role. Native placement is CPUs `0–95`, t96, np1, context 262144, interleave all and split f16 KV. Both arms use the same three target shards and Q8 MTP drafter. The archived question manifest `1532906b4a754673937027e73e2023d8eee7ed5d08f084c207a60ac81460adb1` contains 200 MMLU-Pro and 195 GPQA questions. Each chat request carries seed 42, temperature 0, reasoning off and a 4,096-token cap. The row uses the original Q2 request form, answer grader and 0.05 per-suite regression comparator. It compares questions that completed without truncation in both arms and reports each arm's truncation count and scoped accuracy. A technical failure preserves the ledger and produces an out-of-coverage verdict. [Selected image binding](selected-matrix-binding.json) · [Signed quality cap](../../../handoffs/active/v11-promotion-checklist.md)

The runner preserves each request and response, score, finish reason, error and the digest of its live runtime receipt. The native launch rehashes the pinned inputs and checks the exact process placement and mapped llama/ggml objects. Resume validates the request and runtime evidence already on disk before continuing. The stage selftest, old smoke replay and offline checkpoint fixture passed. The fixture instantiated the reused Q2 harness, checked both native argv and model roles, and rejected a mutated runtime receipt. The publisher noted the legacy v10 store's absent `BUILD-IDENTITY.json` and the inherited dirty checkout marker in the saved served reference. The v10 store remains identified by the signed freeze and its pinned manifest. [v10 freeze](../../operator/ratify_v10_final_freeze_20260922.json)

| Receipt | SHA-256 |
|---|---|
| Staged `SOURCE.sha256` | `61a63bbb618d5f04086720291de31bbfd32888e61636e5496c904ab7c3439ed2` |
| Staged `launch.sh` | `a36f146e9fced460ec860506a20225e8d6f14d1c4e0703aeda4925b4c0985590` |
| `accuracy/publisher-rehearsal.log` beside the row | `4d2922f9e0b0a3bf46cbf47354acb486707f07e6326cec6b0757973ec9e271db` |

The rehearsal triggered a hub-view timeline refresh. Its captured process tree, inherited claim, log stamps and possible overlap window are in `accuracy/rehearsal-hub-refresh-observation.json` beside the row. The elapsed-time owner can use that receipt to grade the overlap independently of task quality. The aged-boot authorization is carried in the staged source and remains visible in any native result. [Current-boot instruction](AUTHORIZATION.json)

Next: after the dedicated full-CPU window opens, the campaign owner publishes the staged packet, requires its fresh two-arm smoke, and brackets native accuracy with live placement, runtime and input evidence. The direct smoke cannot serve as a gate verdict.
