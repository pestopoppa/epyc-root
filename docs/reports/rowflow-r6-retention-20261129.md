# Attempt-bound R6 smoke accounting

The existing R6 rule exempts harness failures from the three-GPU-smoke daily limit. Its reader lost an earlier exemption when a subsequent pass moved the failure into the normal `superseded` archive. The legacy ledger retained three events, but only the two passes should have been charged. The exact archived failure digest `ffc90d562d91ab9ac7b27d1e394301be5efc0eee35a9e7eee32cd310e5a72cbc` matches its original writer-history reference and timestamp ordering.

Experimental tool commit `a1e8f9edc39746697a9b33a060cb50a7e8d34485`, based on deployed `878948c96`, preserves future classification with each event and recovers legacy exemptions only through a unique attempt-bound, digest-verified record. Missing, altered or ambiguous evidence remains chargeable; an old harness failure cannot exempt a later candidate failure. The budget, operator-only override and trust rules are unchanged.

The sanctioned installer passed 1,578 unit tests and 95 replay cases after 32 targeted tests passed on both reviewed bases. It changed exactly two hot files, `publish_row.py` and `family_strikes.py`; the other 90 installation entries were unchanged, including the frozen engine. A genuine normal allocator tick at 08:23:25 UTC reported zero candidates and supplied the post-install snapshot, with no traceback. The installer and all adopted descendants retired at 08:23:30.736 UTC; its renewed light claim was released.

Before R3, the deployed reader reported two chargeable passes from three unchanged raw ledger events, under budget three and with an empty override list. The live ledger SHA remained `baca3257efd49212357bdd7bb579d07efee998f99626de65e4947f072d4f7577`. A new R3 pass legitimately spends the remaining slot. No counter, failure or original run record was rewritten. R3 rehearsal passed against the installed tool; original refusals remain preserved. This is an admission-accounting repair, not kernel speed or model-quality evidence.

Next: kernel owner completes separately gated R3 readiness and the fixed same-image transfer, then the signed CPU accuracy gate.

[Source, immutable inputs, tests and live verification](../../artifacts/analysis/v11-currentboot-20261128/perf20-screen/rowflow-r6-retention/README.md).
