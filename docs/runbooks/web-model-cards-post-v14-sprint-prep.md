# WEB-MODEL-CARDS-POST-KERNEL-SPRINT-1

Internal operator runbook for the post-T4 v14 sprint. Start the publication pass when the final E23/MI210 receipt bundle is committed, the release/roster decision is approved, and the baseline test and renderer gaps below have been fixed. The five-minute target covers compile, validation and publication handoff with those inputs ready. Pages deployment time is external.

## Inventory and contracts

- Web checkout `/mnt/raid0/llm/epyc-web`, `main@84ea01f6ac5107dd119c06229d77c6fe59864065`, one commit behind live `main@4b3391e02d1f5bf7b05c4b963e9d0294f71b670f` (license/notices). Origin `https://github.com/pestopoppa/epyc-web.git`. Untracked `coordination/` is outside publication inputs.
- Web card data and matrices live in `data/catalog.json`; `app.js` fetches it and renders cards, preview tiles, modal matrices, historical records and levers. `index.html` owns the static release metadata, links and layout. `README.md` duplicates d32k summaries and release text. `EDITORIAL.md` still describes v10/C25/C26. `data/recipe.json` is separate evidence (`amd-ai-lab.recipe.v1`: schema,id,status,title,kernel,hardware,software,model,measurement,source_record), outside the live card renderer. Other tracked files: `styles.css`, `postbios.css`, `tests/browser.cjs`, `.nojekyll`, `CNAME`, `LICENSE`. No package/lockfile, TS/YAML card source, local workflows, bundler or configured linter.
- GitHub Pages API confirmed legacy branch deployment from `main:/`, CNAME `epyc.pestopoppa.com`, status built. Static build requires no command. Dev from web root: `nice -n 19 taskset -c 22-23 python3 -m http.server 8000 --bind 127.0.0.1`. Syntax: `node --check app.js` and `node --check tests/browser.cjs`. Functional: `PLAYWRIGHT_MODULE=/absolute/path/to/playwright node tests/browser.cjs` with Chromium available. No npm test/check targets.
- Root checkout `/mnt/raid0/llm/views/epyc-root-main`. Canonical, curated `data/serving_scoreboard.json` feeds `dashboard/server.py` and `dashboard/panels.py` (`/api/serving_scoreboard`, `/benchmarks`). No whole-scoreboard generator found. `scripts/dashboard/build_chain_timeline.py` builds/inserts the optional trace-derived lever timeline. `check_scoreboard_freshness.py` checks snapshot drift, generation age and newer kernel/handoff evidence.
- `data/web_release_manifest.yaml` + `scripts/dashboard/compile_web_catalog.py` (Python/PyYAML) compile a seeded catalog from committed EIR JSON. `--catalog` defaults to the hub snapshot. `--out` writes staged JSON, `--check` validates existing data, `--dry-run` compiles in memory and repeatable `--card` selects IDs. Seed roster must already match manifest. `scripts/dashboard/verify_web_release.py` checks metadata, roster/retired IDs, receipt cells and argv facts, headlines, byte parity, round-trip and optional CLI baseline (>5% unexplained overlap loss fails with baseline).
- `scripts/dashboard/export_amd_ai_lab.py` is the sync script. With a curated seed (every card has a truthy headline), it replaces only `levers` and `lever_history_eras`. Legacy fallback takes canonical `rows` and emits historical policy. Defaults target root's `repos/epyc-web`; pass explicit paths. `--no-sync-snapshot` writes only web catalog; `--snapshot-only` writes only hub catalog. Default sync copies `.nojekyll`, README, HTML, both CSS files, JS and both JSON files and rewrites `PUBLICATION.md` with old policy text. Use selective sync below to preserve hub trace rendering.
- Schema contracts are executable/observed. There is no standalone JSON Schema. `amd-ai-lab.catalog.v2` keys: `schema,as_of,generated_at,kernel_policy,era,tracks,hardware_envelope,scoreboard,levers,lever_history_eras,prompt_sensitivity_note,records,cuda_reference_footnotes` (footnotes optional in exporter). `epyc.serving_scoreboard.v1` keys: `schema,generated_at,as_of,era,tracks,hardware_envelope,rows,levers,lever_history_eras,prompt_sensitivity_note,source_records`. Dates are ISO strings, tracks/envelope/era are objects, rows/levers/history/records are arrays. Rows currently equal across canonical and public data.
- Every current card has string keys `id,surface,category,status,model,family,quant,spec,workload,unit,gain_display,prefill_display,memory_display,public_summary,notes,headline_value,headline_unit`; objects `single_stream,concurrent,ctx_np_matrix`; array `depth_points`. Stream fields use `value` with optional `label`; depth entries use `label,value`. Optional current keys: `preview_pp,preview_np1,preview_np4,quant_variants,serving_facts,title,legacy_catalog_id,bandwidth_profile`. Renderer also supports `prompt_breakdown`. Validator requires unique roster IDs, manifest-matched variant IDs and columns, matrices, receipt-consistent quant/spec, and short headlines (1–20 chars). The uniform observed keys are the template for new cards.
- Matrix object `{row_axis,col_axis,metric_note,columns:string[],rows:[{row:string,cells:[{num:number|null,value:string,sub?:string}]}],prefill_by_col?:[{num:number|null,sub?:string}]}`; arrays align to columns, labels unique, measured values finite, OOM label `64 GiB OOM` when receipt says OOM. Quant variants have `id,label` and per-variant matrix/metric overrides. Serving facts: `has_drafter,drafter_label,quant,kv_quant,threads,topology`. Lever rows: `step,commit,surface,title,impact,gate`, optionally `verdict,chain_timeline` (internal can also have `handoff,internal`). Timeline `amd-ai-lab.chain_timeline.v1`: units us, window, before/after commit/launches/span_us/kernels (start_us,dur_us), saved_us,n_windows. Historical records: `id,status,title,hardware,headline,detail,source`, optional `matrix_label,matrix_note,matrix_columns,matrix,study`.
- Manifest required top-level `release_id,branch,commit,build,forbidden_prior_tokens,retired_card_ids,protected_static_files,cards`; optional `release_url,allowed_releases[{commit,build}]`. Card declaration `id,selection_policy: max_measured_throughput,columns,receipts` (empty receipts require `carry_forward_reason`); optional `quant_variants,default_quant_variant,allow_regression_reason,unmeasured_cells` keyed `variant|row|col`. Receipt binding `{sha,path,rows,variant?,command_receipts?}` maps row names to NP and merged cell IDs to raw `{sha,path}`. Receipt needs `commit,build,cells["npN@COL"]` with `value,status,pp_tps` as applicable and actual argv via cell/document command, np-scoped commands or collector `spec.model/spec.flags`. Existing compiler checks numeric agreement within 0.05 t/s and argv-derived quant/draft; it does not verify memory/KLD, template, cache RAM, worker mode or adapter claims.

## Current rendering and v14 edit map

Rates, evidence paths and champion SHA/build below are bound to receipts verified in the 2026-12-25 missed-folds audit; any value not yet receipted stays unclaimed. Ports below identify internal roles only. For each changed measured card refresh receipt bindings, matching matrix cells/prefill, preview triplet, headline/streams, notes, serving facts and any affected memory/depth summary. Keep quant/topology/context/concurrency separate.

| Internal role or change | Current public state | Edit after verified receipt |
|---|---|---|
| Qwen4-35B-A3B :8070 | `gpu-qwen4-35b-a3b`, default model is `Q4_K_M`; `Q8_0` PLE is a distinct variant (166.61 t/s d32k np1); CPU card also separate | Update default + `quant_variants[id=q8_0]` for Q8_0 PLE; only update other variants if measured. Confirm reported −10.68 GiB / −34.54% KLD against matched evidence before `memory_display`, `notes` or lever `impact/gate`. W4-scaleup-H/CD-OPD get receipt-linked levers if landed. Reward/rates/evidence per verified receipts (`EIR@e755f24b4`, `EIR@bc7e9797b`, `EIR@7f1aba0ca`). |
| DS41F-1214 :8074 | `cpu-deepseek-v41-flash` 13.96 t/s and `hybrid-deepseek-v41-flash` 21.51 t/s d32k np1, MXFP4 | Bind the receipt-matching surface only. Record `slots: 2` (Wave BW `d4ecc8c0e`), `--cache-ram 16384` (`EIR@520ffdbe4`; supersedes older 8192) and v2 template per `EIR@f7918d1d2` in internal evidence and sanitized recipe notes/lever if verified. Rates per matched receipt only (see section 5 SHAs). |
| Q38FN :8072 | `cpu-qwen38-flash-next` 44.46 (MTP d=5), `hybrid-qwen38-flash-next` 75.76 (MTP d=5), `gpu-qwen38-flash-next` 67.94 (DFlash2), d32k np1 | Bind `--spec-draft-n-max 3` to matching surface and measured rows; update `spec` and `serving_facts[].drafter_label` from argv. Rates per matched receipt only (see section 5 SHAs). |
| LFM2.5-1.2B `worker_fast` | No card | Add verified lever first. If promoted to card, add matching roster declaration and seeded row for measured surface, rate/path per verified receipt (LFM2.5 `worker_fast`, 230+ t/s). Verify quant/worker evidence and compiler support for its argv before adding a matrix. |
| DM-LoRA v3 :8198 | No card | Add verified adapter lever; only add card/manifest row if independently benchmarked and approved. Bind adapter identity and base/adapter comparison; rate/path per verified receipt only. |
| :8083 specialist | Existing `gpu-qwen38-27b` is Qwen3.8, Q8_0 and EXL3 variants | Winner is `Qwen3.8-27B-Q8_0 + DFlash2-Q8_0` (`EIR@7f1aba0ca`); bind to the existing Qwen3.8 card (no Qwen4-27B card). Declare retired IDs only for actual removals. |
| FlashHead two-stage lm_head, SPEC-ZE-TREE-PROTO-1, v14-consolidated/davetha-mmq/glimmer15 | 39 exported levers, v13.1 production, internal champion still v12 | Add/update canonical `levers[].step,commit,surface,title,impact,gate,verdict` and history membership with final E23/MI210 receipts. Update internal `tracks.champion` tip/identity, `as_of/generated_at`; public active release identity in manifest, catalog policy/track/hardware copy, HTML and README only when promotion is approved. Champion SHA/build: `v14@3be46ad2a`; paths per cutover checklist. |

## Preflight blockers from the read-only audit

- RESOLVED: the `verify_web_release.py` `72-79` CPU-pin blocker was fixed in `7db720bbc`; the compiler/pipeline-test pins now also default to 22–23.
- Port guard: `:9002` (voice TTS) is internal-only; add `9002` to the public-scan port pattern `:(8070|8072|8074|8083|8198|9000|9002)`.
- Node syntax passes for both JS files; web and hub catalogs are byte-identical; compiler `--check` passes with the local EIR repo. Browser command stops at missing Playwright. Its assertions also expect v11, retired IDs and old rates. Refresh the assertions and install Playwright/Chromium outside the checkout before the timed pass.
- Exporter drift + chain timeline + canonical scoreboard test run: 22 passed, 1 skipped, 3 failed. Failures are scoreboard age/newer champion handoff, expected 13 vs actual 14 cards, and an obsolete first-card bandwidth-profile assertion. Fix stale assertions against the actual expected roster and evidence; refresh data to clear freshness.
- Compiler rewrites matrices but leaves existing `preview_pp/preview_np1/preview_np4`, `memory_display`, HTML/README and date fields untouched. Explicitly refresh each affected preview, including quant overrides. It removes prompt/bandwidth profiles on recompiled measured cards; reattach only verified compatible evidence. Web `app.js` still uses v12 fallback/modal links (including a visible modal footer); hub has its own renderer. Prepare a receipt-driven link in both and keep intentional historical labels. Update stale editorial/publication copy if published.
- Exporter removes exact `internal`/`internal_store` keys, top-level `source_records` and current lever `handoff`. Curated cards and historical records bypass its scrub. Browser has a DOM path assertion; drift tests check selected leaks. No full paths/credentials gate found. `verify_web_release.py` and `test_web_release_pipeline.py` now default child pins to 22–23 (`test_verify_web_release_affinity.py` 11/11 PASS); the earlier 72–79/16–23 pin blockers are resolved.

## Post-sprint publication pass

**0–1 min.** Use authorized release checkouts based on current upstream. Save published baseline to an external staging directory. Apply the prepared receipt/roster/lever/content updates above. Leave evidence unresolved if any placeholder remains. Keep private raw argv, endpoints and artifact locations in internal evidence; public citations may use approved EIR commit + repository-relative receipt paths. Update date fields for actual publication and use an explicit hardware-era label for new measurements.

**1–3 min.** Run each block in a shell and stop on failure. Set `PLAYWRIGHT_MODULE` to the prepared dependency before running. The first block captures baseline before editing live catalogs. After compilation apply the prepared public preview, date, and recipe-summary changes to the staged catalog before installing it.

```bash
set -euo pipefail
pin() { nice -n 19 taskset -c 22-23 "$@"; }
export HIP_VISIBLE_DEVICES=-1 PYTHONDONTWRITEBYTECODE=1
WEB=/mnt/raid0/llm/epyc-web
ROOT=/mnt/raid0/llm/views/epyc-root-main
EIR=/mnt/raid0/llm/epyc-inference-research
HUB="$ROOT/dashboard/static/amd-ai-lab"
STAGE=$(pin mktemp -d)
pin cp "$WEB/data/catalog.json" "$STAGE/baseline.json"
# Apply prepared manifest and scoreboard changes here. For a roster change,
# seed the new roster in seed.json and retain the original baseline above.
pin cp "$STAGE/baseline.json" "$STAGE/seed.json"
pin python3 "$ROOT/scripts/dashboard/compile_web_catalog.py" --eir-repo "$EIR" --catalog "$STAGE/seed.json" --out "$STAGE/catalog.json"
# Apply prepared preview/date/copy changes to staged output, then install.
pin cp "$STAGE/catalog.json" "$WEB/data/catalog.json"
pin python3 "$ROOT/scripts/dashboard/export_amd_ai_lab.py" --web-dir "$WEB" --no-sync-snapshot
pin cp "$WEB/data/catalog.json" "$HUB/data/catalog.json"
pin cp "$WEB/index.html" "$WEB/README.md" "$HUB/"
# Ensure canonical rows match the staged card facts, and refresh hub PUBLICATION.md.
```

**3–5 min.** Fail closed on any scan match or scan error. `git grep` scans tracked Pages files, with the browser test fixture excluded from the deployable-content scan because it contains the negative path test itself. Inspect the staged file list for newly added files and include them in the scan before approval. Review decoded public JSON and preview DOM for private aliases/paths, nonpublic receipt references, credentials or PII the patterns cannot recognize. Run the existing secret scanner used by the publishing operator if available, with redacted output. Zero findings required.

```bash
pat='/(mnt|home|root|tmp|var|workspace|Users|srv|opt)/|[A-Za-z]:[\\/](Users|Windows)[\\/]|file://|localhost|127\.0\.0\.1|https?://[^/[:space:]]+@|:(8070|8072|8074|8083|8198|9000|9002)\b|"(internal|internal_store|source_records|handoff)"[[:space:]]*:|BEGIN .*PRIVATE KEY|(gh[pousr]_|github_pat_|sk-|AKIA)[A-Za-z0-9_-]{12,}|Bearer [A-Za-z0-9._-]{8,}|(password|api[_-]?key|client[_-]?secret)[[:space:]"=:\x27]+[A-Za-z0-9._-]{6,}'
if pin git -C "$WEB" grep -IlEi "$pat" -- . ':!tests/**'; then exit 1; else test "$?" -eq 1; fi
if pin rg --hidden -il "$pat" "$HUB"; then exit 1; else test "$?" -eq 1; fi
pin python3 "$ROOT/scripts/dashboard/verify_web_release.py" --web-dir "$WEB" --root-dir "$ROOT" --eir-repo "$EIR" --baseline-catalog "$STAGE/baseline.json"
pin node --check "$WEB/tests/browser.cjs"
pin node "$WEB/tests/browser.cjs"
cd "$ROOT"
pin python3 -m pytest -q -p no:cacheprovider scripts/dashboard/tests/ tests/test_dashboard_serving_scoreboard.py
pin git -C "$WEB" diff --check
pin git -C "$ROOT" diff --check
```

Hand off only the reviewed web and root changes through their authorized repository release process. Record final champion SHA/build, committed receipt bindings and verifier/test results with the promotion. After web changes reach main, check `pin gh api repos/pestopoppa/epyc-web/pages/builds/latest --jq '{status,commit}'` and compare the reported built commit to the published SHA. Confirm the live Pages and hub catalogs match the staged bytes and smoke-test the refreshed cards, quant toggles, modal links and hub chain timeline.

## Dec-25 wins: model-card / benchmark rows to populate
| Win | Evidence / note |
|---|---|
| `Qwen3.8-27B+DF2` (:8083) | `EIR@7f1aba0ca` |
| `DS41F-1214` 50G+48T (:8074) | `--cache-ram 16384`, 2 slots |
| `LFM2.5` 230+ t/s (:8102) | `worker_fast` |
| Pure-CPU voice `Pokka Mini` / `nemotron_3_5_q8:1120` | `EIR@c3145a58a` |
| `QSA-GVR` | QSA self-sample top-k patch verified present in sealed `llama.cpp@3be46ad2a`; design `QSA-GVR-TOPK-1` (bit-exact wave64 target 32/32 KLD=0, >=1.4x kernel); no standalone rate claimed |
| `CH-18.b` | SWA reuse, 2.663x warm SWA prompt; `s2-v14-ch18b-swa-reuse-20261225@f8a8d0b0f`, `EIR@e755f24b4` (`ch18b_swa_reuse_v14.patch`) |
| `ASTRA-AUDIT-4` | D=512 MLA Q8_0 SDWA, +15.8% geomean, 36/36, 0 ULP; `EIR@bc7e9797b` (`mla_d512_sdwa_byte_cvt.patch`); v14.1 integration pending, microbench only |
| `T4-v1.2` | sealed 178q base tier (`T4-v1.2 base`, 178 questions) in autopilot Pareto tier switcher; no card rate |
