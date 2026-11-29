# 43fc experimental matrix source readiness

The six selected packets under `conditional-quality/coldreset-qualification/joint-on/rows/v11-signed-matrix-rebind-43fcf2f47665-*` are already bound to full candidate `5b1b1b733334e7ec703672b38d0ee085cd6f21b0`, tree `678fed8be18f36612512516cd2194dd20626e4a2`. Source regeneration is unnecessary for this selection. Paths below are relative to `/mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128`.

- The six specs match `staged-rows.json` (`7aa68dd2d3be02992d9aab5ddebec42fb2254d1164dd131a597990535c664b18`). All 18 declared text source entries, meaning one launcher, job and binding per row, verify. Each launcher uses its own row-bound job. The jobs load the selected config `aa11b4dfd9c311181ffded18be6b6d538e448aa113b223ad3c7a84d37ad7cd23`, shared driver `d48a0dca2bb22ea26c589edbef41bd0a9c6d060b818c986c409320fc50fc114c`, and role-specific input pins. The config, five argv files, five input receipts, corpus and same-current-boot health receipt match their declared metadata hashes.
- The CPU and HIP candidate arms across all five model/device entries select the corresponding `*-20261129-5b1b1b733-c22-n10-mtp-coldreset` store. Both text build identities identify source 5b1 and the same tree. CPU build identity/manifest hash prefixes are `206eb947`/`faea1aba`. HIP prefixes are `e87265b1`/`d74d9b72`. The `21dee` reference in each build identity is parent ancestry. Q38FN's ce6 vocabulary reference is the intentional external input declared by the binding and its role-pins receipt, with recorded hash `e029ad28…`.
- The signed maximum remains 362 cells. A3B GPU resolution 40, 27B GPU grid 62, and A3B GPU, A3B CPU, Q38FN CPU and VL-30B CPU grids 65 each. The selected packet uses the graded r4 joint decision `5059598c…` also named by accuracy r5's `PREDECESSOR.json`.

The superseded runtime dependency chain is `bindings/c22-plus-n10/{candidate-binding.json,c22_matrix.json,staged-rows.json,rows/*/binding.json}`. Its old job/launcher paths follow those bindings into the 21dee stores. `prepare-candidate-bindings.py` hardcodes 21dee. `prepare-selected-row-packets.py` when run as a standalone entry point uses the old `bb0e1aba…` binding. The selected stager reads that file only for the row definitions, Research checkout and engine constants. The top-level `watch-scoped-matrix-receipt.py` and `operator-signed-matrix-rowprefix.py` still name the old six IDs. The selected staging receipt records the result of this tool path, shown for provenance only.

    /usr/bin/python3 -I -B /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/conditional-quality/r4-graded-closeout-20261129-NyTLZg/stage-matrix-from-r5.py --accuracy-binding-sha256 43fcf2f47665a408963f78ce42c143577a48465a19b4768693f1f768e28a71f2

The existing `matrix-live-rehearsals-reviewed.json` in that closeout directory records the missing human `rowprefix-v11-.json` as the sole refusal for each exact selected spec. The receipt remains absent. The selected human decision package names those six IDs and includes the exact VL placement approval for CPUs 0–47,96–143 with interleave 0,1. The VL spec already names that mask and still needs its approved placement override and final rehearsal. No selected row currently has a ready manifest, grant or publisher smoke PASS. This audit hashed only text metadata and source. It ran no generator, test suite, Git command, native workload, binary check or model read.

## Signed coverage reconciliation

The signed plan defines five model/device pairs, four concurrency settings and five per-stream depths:100 shapes per arm. The 27B GPU np8/100k shape is a declared capacity skip, leaving99 eligible shapes in each of v10, C21 and the bound full-candidate arm. A cell contains np concurrent streams; slots are not separate matrix cells. Independent np1 v10 A/A repeats add five roles×five depths=25 visits. Thus297+25=322 grid visits, plus up to40 separate A3B GPU resolution visits, gives362 maximum. The accepted corrected controller restores74 candidate cells previously suppressed by the mistaken arm-name suffix check and separates resolution from grid-only execution. No signed scope is missing or reduced. Capacity refusals and the registered A/A futility rule mean362 is a visit ceiling, not a measured-cell guarantee.

This audit checked text metadata and source only. Full runtime image/model/placement and native cell proofs remain required. The separately signed Q38FN accuracy R5 has completed PASS under its original rule; it is not a matrix result.

Next: kernel owner uses the selected43fc decision package and six specs, preserving the human runtime release and VL placement conditions; do not launch the legacy21dee helpers as the selected lane.

## 2026-11-29 update: scoped release installed

The receipt-absent statement above records the earlier audit. The operator subsequently approved the six selected43fc experimental families and the VL CPU placement 0–47,96–143 with interleave0,1; the exact [archived receipt](../../operator/v11-candidate-decisions-20261129/rowprefix-v11-.json) is installed. The normal selected-row placement rehearsal and current-boot preflight remain necessary. No matrix native cell is established by this update.

Next: kernel owner resumes the signed matrix after the active wrap-up, using the selected43fc packet.
