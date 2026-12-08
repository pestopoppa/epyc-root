# PM-AKAUDIT-B1-B14 disposition — 2026-12-08

Audit definitions are from `handoffs/active/coordination-and-churn-pipeline.md:26`; the original temporary report is absent. Evidence below is source at inspected HEAD `1274a1b366c0e3d1a4b113d68b9f9b30331aeed8`; SHAs identify historical implementation commits, not deployment or live execution. Paths below are relative to the repository. Test paths are under `scripts/coordination/tests/`, implementation paths under `scripts/coordination/rowflow/`. Line numbers refer to inspected HEAD.

| Item and disposition | Implementation commit; code | Test coverage |
|---|---|---|
| B1 CPU-only quiet drain holds CPU, not GPU host cores — LANDED | `4b48a8ed27df575e5a27c5cc3555885595f25227`; `rowflow.py:2304` | `test_rowflow_ak_audit_b1.py:20` |
| B2 release orphaned GPU hold — LANDED | `4b48a8ed27df575e5a27c5cc3555885595f25227`, unstarted-grant correction `77fa04d51c75b21c724021c49106ac959d9c5bc4`; `rowflow.py:6099` | `test_rowflow_ak_audit_keeper.py:48`, `:69` |
| B3 new build claims yield to waiting GPU host cores — LANDED | `4b48a8ed27df575e5a27c5cc3555885595f25227`; `rowflow.py:7013`, `:7274` | `test_rowflow_ak_audit_b3.py:36` |
| B4 short-row slot — LANDED | `4b48a8ed27df575e5a27c5cc3555885595f25227`; `rowflow.py:3432`, `:10888` | `test_rowflow_ak_audit_keeper.py:86` |
| B5 smoke priority ordering — LANDED | `4646e1a3c0993e6e39c0fe054bc6925f36f020e9`; `publish_row.py:1529`, `:1612` | `test_rowflow_ak_smoke_reuse.py:54`, `test_rowflow_b1_b14_acceptance.py:37` |
| B6 three-strike smoke park — LANDED | `74703153523ef39802a4c35b13de67aca72a54c7`; `publish_row.py:1439`, `:1507`, `:2062` | `test_rowflow_ak_smoke_reuse.py:10`, `:25`, `:64` |
| B7 fresh smoke measure enforcement — EXPLICITLY-DEFERRED-OR-DECLINED | `f9d96affbe391f6f65a9e26af29f31832816b20d`; `rowflow.py:4560`, `:4913`; residency retained by `290799730a65ba0ac7d4001b2a7f0bb324e8979b`, `rowflow.py:4549` | `test_rowflow_gpu_estimate_basis.py:137`; `test_rowflow_keeper_batch_20261106.py:210` |
| B8 owner STOP auto-requeue — EXPLICITLY-DEFERRED-OR-DECLINED | `4b48a8ed27df575e5a27c5cc3555885595f25227`; default reverted `4814a9b702a4ed85166c5dbf0acd43cf3464a05d`; `rowflow.py:5752`, `:5825` | `test_rowflow_ak_audit_keeper.py:118`, `:161` |
| B9 same filed RESULT rerun — EXPLICITLY-DEFERRED-OR-DECLINED | warning `5e6064b1c23373dc8d6a9b017a458a738cadf135`; `publish_row.py:1004`, `rowflow.py:7448` | `test_rowflow_same_filed_result.py:8`, `:34` |
| B10 missing kernel store — LANDED | `248618f80d7392cb0b383437a2857914392c8026`; `rowflow.py:834`, `publish_row.py:253` | `test_rowflow_kernel_store.py:27`, `:37` |
| B11 GPU estimate basis — LANDED | `cba16d6ddea637acae4c7cd678b47d2c712a12d9`; `rowflow.py:908` | `test_rowflow_gpu_estimate_basis.py:11`, `:42`, `:129` |
| B12 digit-only WS58_CPUS — LANDED | `4b48a8ed27df575e5a27c5cc3555885595f25227`; `rowflow.py:1780`, `:1792` | `test_rowflow_ak_audit_keeper.py:186`, `:192` |
| B13 retain launcher.out per attempt — LANDED | `4b48a8ed27df575e5a27c5cc3555885595f25227`; `rowflow.py:1803`, `:5951` | `test_rowflow_ak_audit_keeper.py:206`, `:218` |
| B14 IDLE-VIOLATION feeds placement — LANDED | `4b48a8ed27df575e5a27c5cc3555885595f25227`; `rowflow.py:10774`, `:11818` | `test_rowflow_ak_audit_keeper.py:244`, `:263` |

B5/B6 and B11 need no additional guard: existing ordering, park/unpark, and GPU basis validation cover them. B7's missing fresh measurement remains warning-only with `SMOKE_MEASURE_ENFORCE=False`; changing that boundary is held by PM-SMOKE-ENFORCE-REENABLE. Residency is still enforced independently. B8 owner STOP remains a pause by default; auto-requeue is opt-in. B9 explicitly declines making the existing identity-and-result match warning a refusal: legitimate identical reruns remain possible; the warning is logged. B10 refuses a missing or invalid **declared** store, including direct publication; requiring a store declaration for every row is declined because rows need not all use a kernel store.

The differently named B1/B14 acceptance fixture also exercises five-row priority drain and orphan alert (`test_rowflow_b1_b14_acceptance.py:37`, `:61`) and GPU smoke region/residency predicate (`:95`); these labels are not substitutes for audit B1/B14 above. Tests use fixtures and do not establish deployment or real GPU residency.

Validation: exact requested pinned system Python 3.12.3 acceptance suite: 45 passed. Additional pinned B1/B3/B4/B5/B6/B8/B10/B12/B13/B14 fixture suites: 45 passed. No Python files changed; ruff on touched Python files is not applicable. No held loop started and no GPU run was made.
