# Cluster X3 Deep Dive — Obsidian Knowledge Ecosystem & Compile-at-Ingest Wiki (Sweep 1)

**Batch:** 2026-11-30 X-Distilled Rebuilt Intake Batch (Cluster X3)  
**Date:** 2026-11-30  
**Local codepins audited:** `epyc-root @ a62196d4bf54`, `epyc-orchestrator @ 5cdf65bf7383`  
**Reset Directive posture:** Post-2026-11-29 (`vidya-belief-quarantine` active; zero `VB-*` tasks; zero inference/GPU runs)  
**Assigned sources (8 new):** 1 operator-distilled inline text source (`X3-01`) + 7 public GitHub repositories (`X3-02`..`X3-08`), plus cross-reference updates on existing `intake-3118` and `intake-3119`.

---

## 1. Executive Summary & Verdicts

| ID | Source | Type | Pinned HEAD / Revision | Read Depth | Verification | Verdict | Core Grounded Takeaway |
|---|---|---|---|---|---|---|---|
| `X3-01` | `inline:operator-paste-2026-11-30-rvaniaaaa-second-brain-compiler` | blog | Operator distillation (2026-11-30) of `@rvaniaaaa` 2026-08-20 essay + 2026-11-07 quoting post | — | `stage1-unverified` | `worth_investigating` | Unverified opinion essay with zero measurements; surfaces two **real, locally verified code gaps** when cross-checked against our stack: (a) `epyc-orchestrator` SkillBank 50% batch provenance truncation + missing trajectory rollback (`EVL-10`), and (b) `epyc-root/wiki/` lacking non-Vidya staleness & overturned-citation lint (`lint_wiki.py`). |
| `X3-02` | `kepano/kepano-obsidian` | repo | `473697347a0eaac790a6596229c741b3915f3b77` (2026-01-08, MIT) | `PARTIAL` | `dive-verified` | `worth_investigating` | Clean 7-folder bottom-up vault schema, 51 typed frontmatter properties (`.obsidian/types.json`), and 30 declarative YAML `.base` views (`Attachments.base` orphan check, `Backlinks.base`, `Projects.base`). Useful as an optional operator personal vault template; `epyc-root/wiki/` already has stronger Python schema gates (`SCHEMA.md`, `validate_intake.py`) and needs no frontmatter migration. |
| `X3-03` | `obsidianmd/jsoncanvas` | repo | `456f843cb293df4f4ab1763e22ccb46a80b307c8` (2026-07-24, MIT) | `FULL` | `dive-verified` | `adopt_patterns` | Authoritative JSON Canvas 1.0 specification (`spec/1.0.md`). Direct conformance audit of `epyc-orchestrator/src/canvas_export.py` and `src/canvas_import.py` exposed **4 concrete spec/layout defects** (duplicate shared node IDs, incomplete `file`/`link`/`group` schema + leaked `label`, loose `validate_canvas_schema()` accepting floats/missing required fields, and overlapping hypothesis/evidence grids). |
| `X3-04` | `kepano/40-questions` | repo | `10e6de763e01eb00c7bd18a6cf02b90fbe1f239f` | `FULL` | `dive-verified` | `worth_investigating` | Pure personal reflection prompt lists (40 annual + 40 decade Proust-inspired questions across 43 language table rows). Zero software or ML content; retain only as an optional operator periodic-review prompt pattern (knowledge-only). |
| `X3-05` | `obsidianmd/obsidian-releases` | repo | `b35f80223b609c59125c773af12e921a6e578cf4` | `PARTIAL` | `dive-verified` | `worth_investigating` | Closed-source Obsidian desktop release manifest (`desktop-releases.json` with `hash` + cryptographic `signature`) plus community registries (11,077 plugins, 1,074 themes, 175 removed plugins, 7 deprecated-version blocklists). Reference catalog/supply-chain metadata pattern only; note that recent entries carry an explicit unreviewed-by-staff disclaimer and `validate-plugin-entry.yml` cited by `obsidian-sample-plugin/AGENTS.md` is absent at HEAD. |
| `X3-06` | `obsidianmd/obsidian-sample-plugin` | repo | `07ceb81d1fb3384af611ebf665a1ec42a7e5926d` (2026-08-02, 0-BSD) | `FULL` | `dive-verified` | `worth_investigating` | Clean TypeScript + `esbuild` + `eslint-plugin-obsidianmd` plugin scaffold (`src/main.ts` -> `main.js`, `manifest.json`, `versions.json`) plus a 269-line offline-by-default `AGENTS.md`. Dormant scaffold only if the operator ever builds a local Obsidian plugin over `epyc-root/wiki/` or `.canvas` files; unnecessary today since Obsidian opens `.md` and `.canvas` natively. |
| `X3-07` | `kepano/obsidian-minimal` | repo | `6d260b4e0ce60e9563b2d9a268310b88934d0384` (MIT) | `PARTIAL` | `dive-verified` | `not_applicable` | Pure Obsidian UI CSS theme (`theme.css`/`Minimal.css`, v9.1.4) + visual helper classes (`cards`, `img-grid`) + 23 alternate checkbox styles. Grounded decline: zero data-model, inference, memory, or governance primitives; alternate Markdown checkbox markers conflict with `scripts/handoffs/index_state.py`'s strict `- [ ]`/`- [x]` contract. |
| `X3-08` | `kepano/flexoki` | repo | `8d723bac4a9ac46adfdf99d42155286977aac72a` (MIT) | `PARTIAL` | `dive-verified` | `not_applicable` | Pure cosmetic analog-ink color palette (`paper #FFFCF0` to `black #100F0F`, 8 hues `50..950` in hex/RGB) + terminal/editor theme ports. Grounded decline: visual styling palette only; zero applicability to inference, memory, orchestration, or knowledge compilation pipelines. |

---

## 2. Source-by-Source Claim Verification Tables

### 2.1 `X3-01` — INLINE SOURCE 5: `@rvaniaaaa` "The Second Brain Is Not a Storage System. It's a Compiler." + 7-Repo Quoting Post

- **Locator:** `inline:operator-paste-2026-11-30-rvaniaaaa-second-brain-compiler` (`source_type: blog`, `discovered_via: input`, `verification: stage1-unverified`, `claim_anchors: []`)
- **Provenance / Quarantine:** Operator-distilled summary of `@rvaniaaaa` 2026-08-20 X Article and 2026-11-07 quoting post (rebuilt on 2026-11-30 to require no X access). Duplicates the underlying X sources previously logged as `intake-3119` (essay) and `intake-3118` (7-repo quoting post), preserved as an inline zero-X-access record per batch scope. Under External Content Quarantine, all statements are treated strictly as unverified author claims, never empirical measurements.

| # | Author Claim (Quarantined Inline Text) | Primary-Source / Local Grounding Status | Evidence / Grounding Notes |
|---|---|---|---|
| 0 | Compile-at-ingest (`raw/` → `wiki/` → `output/` + living `CLAUDE.md`) pays understanding cost once at ingest rather than per RAG query, citing Karpathy's April 2026 LLM Wiki. | **PARTIAL / REATTRIBUTED (historical overlap)** | Karpathy's gist (`intake-268`) specifies `raw/wiki/schema`; the `raw/wiki/output` folder layout and per-project `CLAUDE.md` loop come from downstream walkthroughs (`intake-2617`, `intake-2619`), as established in our 2026-11-02 audit of `intake-268`. `epyc-root` already implements a three-layer compiled wiki (`wiki.yaml`, `wiki/source_manifest.json` tracking 3,203 sources, 30 `wiki/*.md` pages, `wiki_writer_review.py`). |
| 1 | Daily compilation loop: ingest new inputs, link them, flag pages not updated in `>2 weeks` as stale, check recent additions for contradictions, and emit a `changed / linked / flagged` brief. | **UNVERIFIED (essay); SURFACES REAL LOCAL GAPS** | No measurements in the essay. Local cross-check of `.claude/skills/project-wiki/scripts/lint_wiki.py` (`epyc-root @ a62196d4bf54`) confirms three concrete local gaps (Section 4 below): `check_stale_entries()` checks only `handoffs/active/*.md` (never `wiki/*.md`), `check_conflicted_citations()` relies on quarantined `vidya cite-check`, and `check_contradictions()` reads a nonexistent `data/vidya/contradiction_queue.jsonl`. |
| 2 | Poison amplification is the core compiler failure mode: *"a bad source has touched fifteen pages before you notice"* (worse than isolated retrieval errors). | **UNVERIFIED (essay); SURFACES CRITICAL SKILLBANK GAP** | Corroborates `intake-2621` and `intake-3119` conceptually. Local forensic audit of `epyc-orchestrator @ 5cdf65bf7383` (`orchestration/repl_memory/distillation/pipeline.py:511-513` and `skill_bank.py`) reveals a concrete local vulnerability: `_raw_to_skill()` truncates `source_trajectory_ids` to `[:10]` out of `DEFAULT_BATCH_SIZE = 20`, leaving 50% of batch trajectories unattributed, and `SkillBank` lacks reverse trajectory/batch rollback or pre-merge revision snapshots (Section 5 below). |
| 3 | Compilation value only appears past `~50-100` well-compiled sources; requires paid Claude Desktop for scheduled tasks. | **UNVERIFIED / NARROWED** | Author intuition with zero measurement (contrast `intake-2621`, which independently cites 50–100 sources as where append-only wiki contradictions begin compounding!). For EPYC SkillBank (`M-11a`), readiness is governed by trajectory pool diversity (`>=2,000` real success/failure rows, `memory-program.md:82`), not this essay's heuristic. Claude Desktop dependency is irrelevant to EPYC's local self-hosted tooling. |
| 4 | 2026-11-07 quoting post curates 7 Obsidian-team GitHub repos (`kepano-obsidian`, `jsoncanvas`, `obsidian-releases`, `obsidian-sample-plugin`, `40-questions`, `obsidian-minimal`, `flexoki`). | **VERIFIED VIA SIBLINGS `X3-02`..`X3-08`** | All 7 repos exist publicly at verified HEAD SHAs and are individually dive-verified below (`X3-02`..`X3-08`). Only `jsoncanvas` (`X3-03`) yields direct code-level fixes; `obsidian-minimal` and `flexoki` are strictly cosmetic. |

---

### 2.2 `X3-02` — `kepano/kepano-obsidian` (`@ 473697347a0eaac790a6596229c741b3915f3b77`)

- **Clone + Fetch:** Shallow-cloned (`2026-01-08 16:01:50 -0800`, `"Update attachments"`, MIT license, matches `@4736973`). Primary files fetched via `fetch_helper.py`: `Readme.md`, `.obsidian/types.json`, `.obsidian/core-plugins.json`, `Categories/Evergreen.md`, `Templates/Bases/Attachments.base`, `Templates/Bases/Projects.base`, `Notes/Evergreen notes turn ideas into objects that you can manipulate.md`.
- **Read depth:** `PARTIAL` (inspected repo layout, all 6 `.obsidian/*.json` configs, `Readme.md`, `LICENSE`, 21 `Categories/*.md`, representative `Templates/*.md` & `Templates/Bases/*.base`, and sample `Notes/`/`References/`/`Clippings/`; did not read every remaining personal media `.base` file).

| # | Extracted Claim | Verification | Raw Anchor File & Span |
|---|---|---|---|
| 0 | Minimalist 7-folder bottom-up vault template (`Attachments`, `Categories`, `Clippings`, `Daily`, `Notes`, `References`, `Templates`) explicitly framed as a non-dogmatic example linked to `stephango.com/vault`. | **CONFIRMED** | `kepano_obsidian_readme.meta.json` (`Readme.md:1-3`) |
| 1 | Centralized typed YAML frontmatter property registry in `.obsidian/types.json` declares 51 typed fields (`aliases`, `cssclasses`, `tags`, `categories`, `created`, `last`, `date`, `topics`, `rating`, `year`, `author`, `published`, `status`, `source`, etc.) across `multitext`/`text`/`date`/`number`/`tags`/`aliases`. | **CONFIRMED** | `kepano_obsidian_types.meta.json` (`.obsidian/types.json:1-15`) |
| 2 | Core plugin config enables native `"canvas": true` and `"bases": true` (30 declarative YAML `.base` views under `Templates/Bases/`), including `Projects.base` category filtering (`!file.name.contains("Template")` + `note.categories.contains(link("Projects"))`) and `Attachments.base` unused-attachment orphan detection (`formula.links.isEmpty()`). | **CONFIRMED** | `kepano_obsidian_core_plugins.meta.json`, `kepano_obsidian_projects_base.meta.json`, `kepano_obsidian_attachments_base.meta.json` |
| 3 | Evergreen note workflow composes atomic idea notes (`tags: [0🌲]`) into higher-order claims via `[[wikilink]]` titles usable directly inside prose sentences. | **CONFIRMED** | `kepano_obsidian_evergreen_cat.meta.json`, `kepano_obsidian_evergreen_note.meta.json` |

**Audit vs `epyc-root/wiki/SCHEMA.md` and `docs/`:**
- **Structure contrast:** `kepano-obsidian` keeps notes flat in 7 semantic buckets and relies on YAML frontmatter (`categories: ["[[Projects]]"]`) + `.base` query views. By contrast, `epyc-root/wiki/` uses 30 flat topic pages (`wiki/<slug>.md`) with bold header lines (`**Category**: ...`) governed by `wiki/SCHEMA.md` (`schema_version: "1.0"`, permissive-consumption contract) and `wiki.yaml`, while `docs/` uses deep task/evidence trees (`docs/{audits,design,evidence,guides,reference,reports,reviews,runbooks}` — 619 files in `source_manifest.json`) without YAML frontmatter.
- **Assessment:** Do **not** migrate `epyc-root/wiki/` or `docs/` to Obsidian YAML frontmatter or `.base` files — `validate_intake.py`, `index_state.py`, and `lint_wiki.py` already enforce stricter schema and cross-reference contracts in plain Python/Git without proprietary client coupling. Two patterns worth noting only if the operator opens `epyc-root` in Obsidian as a read-only viewer: (1) `Attachments.base`'s `formula.links.isEmpty()` orphan asset view parallels `lint_wiki.py:check_wiki_orphans`, and (2) flat bottom-up category linking reinforces our existing `wiki/INDEX.md` + `SCHEMA.md` taxonomy.

---

### 2.3 `X3-03` — `obsidianmd/jsoncanvas` (`@ 456f843cb293df4f4ab1763e22ccb46a80b307c8`)

- **Clone + Fetch:** Shallow-cloned (`2026-07-24 08:53:51 -0700`, `"Merge pull request #69 from Biggerflip/ideaflip-json-canvas"`, MIT license, matches `@456f843`). Primary files fetched via `fetch_helper.py`: `readme.md`, `spec/1.0.md`, `sample.canvas`, `docs/apps.md`.
- **Read depth:** `FULL` (read entire specification `spec/1.0.md` [102 lines], `readme.md`, `sample.canvas`, `docs/apps.md`, `LICENSE`).

| # | Extracted Claim | Verification | Raw Anchor File & Span |
|---|---|---|---|
| 0 | JSON Canvas 1.0 (2024-03-11, MIT) is an open `.canvas` JSON format with two optional top-level arrays (`nodes`, `edges`) created for longevity, readability, interoperability, and extensibility. | **CONFIRMED** | `jsoncanvas_readme.meta.json`, `jsoncanvas_spec_1_0.meta.json` (`spec/1.0.md:1-10`) |
| 1 | `nodes[]` is ordered ascending by z-index (first rendered below, last on top); every node requires unique string `id`, `type` in `{text, file, link, group}`, and **integer** pixel `x`, `y`, `width`, `height`, plus type-specific required attributes (`text` for `text`, `file` + optional `#`-prefixed `subpath` for `file`, `url` for `link`; `group` adds optional `label`, `background`, `backgroundStyle` in `{cover, ratio, repeat}`). | **CONFIRMED** | `jsoncanvas_spec_1_0.meta.json` (`spec/1.0.md:16-63`) |
| 2 | `edges[]` requires unique `id`, `fromNode`, `toNode`; optional `fromSide`/`toSide` in `{top, right, bottom, left}`, `fromEnd` (`none` default / `arrow`), `toEnd` (`arrow` default / `none`), `color`, and `label`. | **CONFIRMED** | `jsoncanvas_spec_1_0.meta.json` (`spec/1.0.md:64-89`) |
| 3 | `canvasColor` accepts hex strings (e.g., `"#FF0000"`) or six theme-adaptive numeric presets (`"1"` red, `"2"` orange, `"3"` yellow, `"4"` green, `"5"` cyan, `"6"` purple) with intentionally undefined RGB values. | **CONFIRMED** | `jsoncanvas_spec_1_0.meta.json` (`spec/1.0.md:91-102`) |
| 4 | Ecosystem directory (`docs/apps.md`) lists 7 implementing apps (Obsidian, Kinopio, Flowchart Fun, hi-canvas, OrgPad, Charkoal, Ideaflip), 3 converters (Heptabase, Mermaid, Property Graph Exchange), and 10 language libraries including Python `PyJSONCanvas`. | **CONFIRMED** | `jsoncanvas_apps.meta.json` (`docs/apps.md:5-39`) |

*(Full line-by-line conformance check against `epyc-orchestrator/src/canvas_export.py` and `src/canvas_import.py` is in **Section 3** below.)*

---

### 2.4 `X3-04` — `kepano/40-questions` (`@ 10e6de763e01eb00c7bd18a6cf02b90fbe1f239f`)

- **Fetch:** Resolved via `git ls-remote` (matches `@10e6de7`); fetched `README.md`, `year.md`, `decade.md` via `fetch_helper.py`.
- **Read depth:** `FULL` (read full English `README.md`, all 40 `year.md` questions, all 40 `decade.md` questions; skipped non-English files in `translations/`).

| # | Extracted Claim | Verification | Raw Anchor File & Span |
|---|---|---|---|
| 0 | Maintains two personal 40-question reflection rituals — yearly (`year.md`, Oct 2016) and Proust-inspired decade (`decade.md`, Jan 2022) — plus community translations indexed by ISO 639-1 codes (43 language rows in `README.md`). | **CONFIRMED** | `forty_questions_readme.meta.json` (`README.md:1-16,60-74`) |
| 1 | Core design principle is longitudinal comparability across repeated cycles (*"What is more interesting than each individual answer are the trends that emerge after years of answering the same questions"*), with zero software, ML, or empirical evaluation artifacts. | **CONFIRMED** | `forty_questions_readme.meta.json` (`README.md:64`), `forty_questions_year.meta.json`, `forty_questions_decade.meta.json` |

**Honest scoping:** Personal reflection checklist; knowledge-only inspiration for an optional structured operator campaign/quarter retrospective template. No code or benchmark work warranted.

---

### 2.5 `X3-05` — `obsidianmd/obsidian-releases` (`@ b35f80223b609c59125c773af12e921a6e578cf4`)

- **Fetch:** Resolved via `git ls-remote`; fetched `README.md`, `plugin-review.md`, `desktop-releases.json`, `community-plugins-removed.json`, `community-plugin-deprecation.json` via `fetch_helper.py`, plus programmatic schema audit of `community-plugins.json` (3.45 MB), `community-css-themes.json` (188 KB), and `.github/workflows/`.
- **Read depth:** `PARTIAL` (read full README, review pointer, desktop manifest, removed/deprecation registries, and programmatically verified schemas + counts of the full plugin/theme catalogs; did not read all 11,077 plugin entries or 3.24 MB download-stats JSON).

| # | Extracted Claim | Verification | Raw Anchor File & Span |
|---|---|---|---|
| 0 | Public release/catalog repo for closed-source Obsidian (explicitly *not* open-source app code); hosts `desktop-releases.json` carrying `minimumVersion`, `latestVersion`, `downloadUrl`, base64 `hash`, and cryptographic `signature` for both stable and `beta` channels (at HEAD: `1.15.1`, `minimumVersion: 1.1.9`). | **CONFIRMED** | `obsidian_releases_readme.meta.json` (`README.md:3-5`), `obsidian_releases_desktop.meta.json` (`desktop-releases.json:1-14`) |
| 1 | Community plugin pull model indexes `{id, name, author, description, repo}` in `community-plugins.json` (11,077 entries at HEAD), reads `manifest.json`/`README.md` from GitHub, resolves compatibility via `versions.json`, and downloads `manifest.json`, `main.js`, `styles.css` from exact SemVer-tagged GitHub releases. | **CONFIRMED** | `obsidian_releases_readme.meta.json` (`README.md:17-25`) |
| 2 | Maintains explicit supply-chain lifecycle registries: `community-plugins-removed.json` (175 entries with `{id, name, reason, issue?}`), `community-plugin-deprecation.json` (7 plugin version-blocklists), and `community-css-themes.json` (1,074 themes with `{name, author, repo, screenshot, modes, legacy?}`). | **CONFIRMED** | `obsidian_releases_plugins_removed.meta.json`, `obsidian_releases_deprecation.meta.json` |
| 3 | Supply-chain nuance: recent `community-plugins.json` descriptions carry `"- This plugin has not been manually reviewed by Obsidian staff."`, and `.github/workflows/validate-plugin-entry.yml` referenced by `obsidian-sample-plugin/AGENTS.md:78` is absent at HEAD (only `mirror-community-json.yml` and `plugin-stat.yml` exist). | **CONFIRMED (audit finding)** | GitHub API `.github/workflows` listing + `community-plugins.json[-1]` at `b35f8022` |

**Honest scoping:** Catalog/release metadata reference only; useful design reference if EPYC ever maintains a signed tool/skill registry with explicit version-blocklist and removal-reason ledgers, but zero direct EPYC runtime dependency.

---

### 2.6 `X3-06` — `obsidianmd/obsidian-sample-plugin` (`@ 07ceb81d1fb3384af611ebf665a1ec42a7e5926d`)

- **Clone + Fetch:** Shallow-cloned (`2026-08-02 10:56:53 -0500`, `"Fix the year"`, 0-BSD license). Primary files fetched via `fetch_helper.py`: `README.md`, `manifest.json`, `src/main.ts`, `AGENTS.md`.
- **Read depth:** `FULL` (read `README.md`, `manifest.json`, `src/main.ts`, `src/settings.ts`, `AGENTS.md`, `package.json`, `LICENSE`).

| # | Extracted Claim | Verification | Raw Anchor File & Span |
|---|---|---|---|
| 0 | Official 0-BSD TypeScript plugin template (`src/main.ts` -> bundled `main.js` via `esbuild 0.25.5`, zero unbundled runtime deps) with preconfigured `eslint-plugin-obsidianmd` lint CI and `npm version` SemVer bump syncing `manifest.json` + `versions.json`. | **CONFIRMED** | `obsidian_sample_plugin_readme.meta.json` (`README.md:1-65`), `obsidian_sample_plugin_manifest.meta.json` (`manifest.json:1-11`), `package.json` |
| 1 | `src/main.ts` demonstrates ribbon icon, status bar item, three command types (`callback`, `editorCallback`, `checkCallback`), `Modal`, `PluginSettingTab` (`loadData`/`saveData`), and automatic cleanup via `registerDomEvent` and `registerInterval`. | **CONFIRMED** | `obsidian_sample_plugin_main_ts.meta.json` (`src/main.ts:17-102`) |
| 2 | Ships a 269-line `AGENTS.md` codifying strict offline-first security rules (*"Default to local/offline operation... Never execute remote code, fetch and eval scripts... Minimize scope: read/write only what's necessary inside the vault"*). Note: `AGENTS.md:78` points to a nonexistent `validate-plugin-entry.yml` in `obsidian-releases`. | **CONFIRMED (with link-drift caveat)** | `obsidian_sample_plugin_agents.meta.json` (`AGENTS.md:102-114`) |

**Honest scoping:** Dormant template only if the operator later decides to write a custom Obsidian UI plugin (e.g., to trigger `import_canvas_edits` or render `epyc-root` handoff status inside Obsidian). Zero immediate action — Obsidian natively opens `.md` and `.canvas` files without custom plugin code.

---

### 2.7 `X3-07` — `kepano/obsidian-minimal` (`@ 6d260b4e0ce60e9563b2d9a268310b88934d0384`)

- **Fetch:** Resolved via `git ls-remote`; fetched `README.md` (304 lines) and `manifest.json` via `fetch_helper.py`.
- **Read depth:** `PARTIAL` (read full `README.md` and `manifest.json`; skipped 266 KB compiled CSS/SCSS sources).

| # | Extracted Claim | Verification | Raw Anchor File & Span |
|---|---|---|---|
| 0 | MIT-licensed cosmetic CSS theme (`theme.css` / `Minimal.css`, v9.1.4, `minAppVersion: 1.14.0`) for Obsidian desktop/mobile with companion UI plugins (`obsidian-minimal-settings`, `obsidian-hider`), preset color schemes, per-file `cssClasses` layout helpers (`cards`, `img-grid`, `table-wide`), and 23 alternate checkbox styles. | **CONFIRMED** | `obsidian_minimal_readme.meta.json` (`README.md:5-60,133-228`), `obsidian_minimal_manifest.meta.json` (`manifest.json:1-8`) |

**Explicit grounded `not_applicable` rationale:** Pure client-side Obsidian CSS styling with zero inference, memory, routing, or knowledge-engineering primitives. Moreover, its 23 alternate Markdown checkbox tokens (`- [/]`, `- [-]`, `- [>]`, etc.) are explicitly incompatible with `epyc-root`'s checkbox governance contract (`scripts/handoffs/index_state.py` counts strict `- [ ]` / `- [x]` state only).

---

### 2.8 `X3-08` — `kepano/flexoki` (`@ 8d723bac4a9ac46adfdf99d42155286977aac72a`)

- **Fetch:** Resolved via `git ls-remote`; fetched `README.md` (297 lines) via `fetch_helper.py`.
- **Read depth:** `PARTIAL` (read full `README.md` including complete base + 400/600 + 50–950 extended hex/RGB color tables and port directory; skipped individual app config files).

| # | Extracted Claim | Verification | Raw Anchor File & Span |
|---|---|---|---|
| 0 | MIT-licensed cosmetic color palette inspired by analog printing inks and warm paper (`paper #FFFCF0` through `black #100F0F`, 8 accent hues in standard `400/600` and extended `50..950` hex/RGB ramps), ported to ~45 terminals, editors, and UI frameworks (Alacritty, Neovim, VS Code, Obsidian, Tailwind, Matplotlib, etc.). | **CONFIRMED** | `flexoki_readme.meta.json` (`README.md:3,86,99-151`) |

**Explicit grounded `not_applicable` rationale:** Purely cosmetic hex/RGB color specification for editors and terminals with zero applicability to LLM inference, memory, routing, evaluation, or compiled-wiki logic.

---

## 3. Critical Local Cross-Check: `epyc-orchestrator` JSON Canvas 1.0 Conformance Audit

Audited files in `epyc-orchestrator @ 5cdf65bf7383`:
- `/workspace/repos/epyc-orchestrator/src/canvas_export.py` (689 lines)
- `/workspace/repos/epyc-orchestrator/src/canvas_import.py` (503 lines)
- `/workspace/repos/epyc-orchestrator/src/tools/canvas_tools/__init__.py` (270 lines)
- `/workspace/repos/epyc-orchestrator/tests/test_canvas_export.py` (363 lines)
- `/workspace/repos/epyc-orchestrator/tests/test_canvas_import.py` (422 lines)

Against **`obsidianmd/jsoncanvas @ 456f843c` (`spec/1.0.md`, Version 1.0 — 2024-03-11)**:

| Spec 1.0 Clause | Spec Requirement (`spec/1.0.md`) | `src/canvas_export.py` Status | `src/canvas_import.py` Status | Concrete Defect / Finding |
|---|---|---|---|---|
| **Top-level arrays** (`:5-10`) | Optional `nodes[]`, optional `edges[]` | **PASS** (`to_dict()` emits both arrays, `:128-133`) | **PASS** (`parse_canvas()` defaults missing keys to `[]`, `:137-140`) | None. |
| **Node `id` uniqueness** (`:22`) | Required string, **unique** across `nodes[]` | **FAIL (BUG)** | **PASS** (detects duplicates at `:470-472`) | `export_hypothesis_graph()` (`:343-353`, `:385-395`) and `export_failure_graph()` (`:508-518`, `:553-563`) emit a new `CanvasNode(id=e_id|s_id|m_id)` inside the per-parent loop **without deduplicating**. Any `HypothesisEvidence` linked to >=2 hypotheses (or supporting one & contradicting another), or any `Symptom`/`Mitigation` shared across >=2 `FailureMode`s, emits duplicate node IDs — violating Spec 1.0 AND failing our own `validate_canvas_schema()`. |
| **Node `type` & type-specific required fields** (`:23-62`) | `type` in `{text, file, link, group}`; `text` reqs `text`; `file` reqs `file` + opt `#`-prefixed `subpath`; `link` reqs `url`; `group` opt `label`, `background`, `backgroundStyle` in `{cover, ratio, repeat}` | **PARTIAL / BUG** (`:61-90`) | **FAIL (BUG)** (`:474-482`) | (1) `CanvasNode` docstring lists `"text", "group", "file", "link"`, yet lacks `file`, `subpath`, `url`, `background`, `backgroundStyle` fields — calling `CanvasNode(type="file"\|"link")` emits invalid nodes missing required fields. (2) `CanvasNode.to_dict()` (`:88-89`) emits `label` on **any** node type if set, whereas Spec 1.0 defines `label` only on `group` nodes (and edges). (3) `validate_canvas_schema()` checks `"type" in node` ONLY — never validates the enum, never enforces `text`/`file`/`url` required fields! Indeed `tests/test_canvas_import.py:29` constructs `{"id":"n1","type":"text","x":0,"y":0,"width":100,"height":50}` **with no `"text"` field** and calls it valid. |
| **Coordinates `x, y, width, height`** (`:28-31`) | Required **integer** (pixels) | **PASS** (emits Python `int` everywhere; `:66-69, 234-235`) | **FAIL (BUG)** (`:480`) | `validate_canvas_schema()` checks `isinstance(node[required], int \| float)` — accepting both `float` (violates Spec 1.0 integer requirement) and Python `bool` (`isinstance(True, int)` is `True`). |
| **z-index ordering & spatial layout** (`:16`) | `nodes[]` ordered ascending by z-index (first bottom, last top) | **FAIL (LAYOUT COLLISION)** (`:9, 196, 279, 317`) | N/A | (1) `canvas_export.py:9` falsely claims *"Spatial layout uses force-directed positioning"* — only `_layout_grid` is called (`_layout_radial` is dead code). (2) In `export_hypothesis_graph()`, the 3-column hypothesis grid (`start_x=300`, `NODE_WIDTH=250`, `x_spacing=300` -> cols at `x=300, 600, 900`, right edge `1150`) **directly overlaps** the evidence grid (`start_x=700`, cols at `x=700, 1000`). Because evidence nodes are appended *after* hypotheses, Spec 1.0 ascending z-index draws evidence boxes directly on top of col-1 and col-2 hypothesis nodes! (3) `GROUP_PADDING = 40` (`:46`) is unused; `export_session_context()` (`:659-669`) uses a wide `text` card separator rather than Spec 1.0 `group` containers (if `group` nodes are later added, they must precede child nodes in `nodes[]`). |
| **Edges (`fromNode`, `toNode`, `fromSide`, `toSide`, `fromEnd`, `toEnd`)** (`:64-89`) | Req `id`, `fromNode`, `toNode`; opt sides `{top,right,bottom,left}`; opt ends `{none,arrow}` (defaults `none` / `arrow`) | **PASS (minor gap)** (`:94-118`) | **PARTIAL** (`:484-502`) | Exported edges use valid `fromSide`/`toSide` strings and rely on spec defaults for `fromEnd`/`toEnd` (cannot express undirected or bidirectional edges without adding `fromEnd`/`toEnd` fields to `CanvasEdge`). Also in `export_hypothesis_graph()`, edges use `fromSide="left", toSide="right"` which inverts horizontally for col-2 hypotheses (`x=900 > 700`). Validator never checks `fromSide`/`toSide`/`fromEnd`/`toEnd` enums. |
| **Colors (`canvasColor`)** (`:91-102`) | Hex `"#RRGGBB"` or presets `"1"`..`"6"` | **PASS** (`:49-57`) | **GAP** | `canvas_export.py` uses valid 6-digit hex codes (`#22c55e`, `#eab308`, `#ef4444`, etc.). Optional UX enhancement: mapping to presets `"1"`..`"6"` allows Obsidian light/dark themes to adjust contrast automatically. Validator does not validate `color` format. |

**Bottom line:** Basic `text`-only exports from `canvas_export.py` open in Obsidian today, **provided** no evidence/symptom/mitigation is shared across two parent nodes; shared nodes violate Spec 1.0 ID uniqueness, evidence nodes visually occlude hypothesis col 1–2 cards, `file`/`link`/`group` support is half-wired, and `validate_canvas_schema()` fails to enforce Spec 1.0's core invariants. All four defects are cleanly fixable in ~0.5 engineer-day with zero inference (`DA-X3-1`).

---

## 4. Local Cross-Check: `epyc-root/wiki/` Contradiction, Staleness & Anchor-Rot Gaps

Audited against `epyc-root @ a62196d4bf54` (`wiki.yaml`, `wiki/SCHEMA.md`, `wiki/source_manifest.json`, `.claude/skills/project-wiki/scripts/{lint_wiki,wiki_writer_review}.py`) and prior intake (`intake-268`, `intake-2617`, `intake-2619`, `intake-2620`, `intake-2621`, `intake-3112` `SAG-Wiki`, `intake-3119`):

1. **What `epyc-root/wiki/` ALREADY covers well (do NOT duplicate):**
   - Full three-layer compile separation (`wiki.yaml` compiles 6 source dirs — 3,203 tracked sources in `wiki/source_manifest.json` as of `2026-11-29T19:50:09Z` — into 30 flat `wiki/*.md` pages + `INDEX.md` + `SCHEMA.md`).
   - Strict review-gated draft writer contract (`wiki_writer_review.py`: requires `minimum_confidence: verified`, `>=3` markdown source references, structural lint, and `human`/`measured` review).
   - Structural wiki lint passes already live in `lint_wiki.py`: `wiki_article_structure` (H1, `**Category**`, `## Summary`, `## Source References`), `wiki_link_targets` (resolves every relative `../` link AND `#heading` anchor), `wiki_orphans`, and `unsourced_bullets` (KT-1).
   - `UTM-SAG-CITATOR-AND-EXPANSION-1` (`memory-program.md:272`, `intake-3112`) already queues `SAG-Wiki`'s zero-LLM SHA-256 + byte-range + word-LCS (`CHANGED_THRESHOLD=0.6`) citation relocator for stale handoff anchors.

2. **Three concrete, post-`vidya-belief-quarantine` gaps verified in `lint_wiki.py`:**
   - **Gap W1 — Zero wiki-page staleness detection (`lint_wiki.py:125-137`):** `wiki.yaml:41-42` defines `aging_days: 14` and `stale_days: 30`, matching the essay's 2-week staleness sweep. However, `check_stale_entries(active_dir, ...)` runs **exclusively on `handoffs/active/*.md`** — it never inspects `wiki/*.md` page freshness against `wiki/source_manifest.json` source mtimes! Currently `wiki/.last_compile` is stuck at `2026-09-08`, `source_manifest.json` shows `last_compile: 2026-11-23T10:09:00Z` with `mode: touch:scoped`, and pages like `wiki/INDEX.md` (`Nov 3`), `wiki/chat-templates.md` (`Nov 5`), and `wiki/rag-alternatives.md` (`Nov 10`) are silently unflagged even when underlying sources changed.
   - **Gap W2 — Contradiction & overturned-citation lint passes are disabled/empty post-quarantine (`lint_wiki.py:560-592`):**
     - `check_conflicted_citations()` shells out to `scripts/vidya/cli.py cite-check` — which is now **quarantined under `vidya-belief-quarantine`** (2026-11-29 Reset Directive). Without a lightweight non-Vidya fallback reading `research/intake_index.yaml` directly (`verification == 'dive-overturned'` or `claim_corrections[].effect == 'overturned'`), wiki pages citing overturned intake entries go completely undetected.
     - `check_contradictions()` (`lint_wiki.py:581-591`) reads `data/vidya/contradiction_queue.jsonl` — **verified nonexistent on disk**, so the pass returns `[]` on every run!
   - **Gap W3 — No zero-LLM post-ingest `changed / stale / overturned-cited` diff brief:** `source_manifest.json` already records `last_touch.advanced` (`added/changed/removed` + `scope_paths`), so a deterministic `--wiki-diff-brief` pass in `lint_wiki.py` can emit an operator-readable hygiene digest at zero LLM cost and zero Vidya dependency (`DA-X3-3`).

---

## 5. Local Cross-Check: SkillBank / MemRL Poison Amplification & Rollback Audit (`EVL-10`)

Audited against `epyc-orchestrator @ 5cdf65bf7383`:
- `orchestration/repl_memory/distillation/pipeline.py` (621 lines)
- `orchestration/repl_memory/skill_bank.py` (601 lines)
- `orchestration/repl_memory/skill_evolution.py` (282 lines)
- `scripts/autopilot/actions.py:2788-2826` (`_action_distill_skillbank`)
- `scripts/autopilot/species/structural_lab.py:316-425` (`distill_skillbank`)
- `handoffs/active/memory-program.md` (`EVL-10`, `M-11a`, `M-25`, `UTM-V3`)

Mapping `@rvaniaaaa`'s compile-at-ingest poison-amplification hazard (*"a bad source has touched fifteen pages before you notice"*) directly onto SkillBank distillation reveals **three concrete code-level gaps** that should be closed *before* `M-11a`'s first headline distillation runs:

1. **Gap M1 — 50% Silent Batch Provenance Truncation (`pipeline.py:34, 433, 511-513`):**
   - `DEFAULT_BATCH_SIZE = 20` (`pipeline.py:34`), so every teacher call synthesizes skills from up to 20 trajectories (`batch = trajectories[i : i + self.batch_size]`, line 433).
   - Yet `_raw_to_skill()` (`pipeline.py:511-513`) hardcodes:
     ```python
     source_ids = [t.get("task_id", "unknown") for t in source_trajectories[:10]]
     ```
   - **Impact:** Trajectories at batch indices `10..19` (exactly half of every batch!) have **zero recorded provenance** in `skills.source_trajectory_ids`. A poisoned episodic row in the second half of a batch can contaminate multiple distilled skills while being completely invisible to any provenance audit.
2. **Gap M2 — No Granular Source-to-Skill Rollback or Pre-Merge Snapshot (`skill_bank.py:214-242, 436-438`; `pipeline.py:563-605`):**
   - `_action_distill_skillbank` (`actions.py:2809`) takes only a coarse pre-run `checkpoint_state` snapshot; `SkillBank` exposes only single-skill `deprecate(skill_id)`.
   - `skills` table has **no `distillation_run_id` / `batch_id` column**, **no `find_by_source_trajectory(task_id)` query**, and **no transitive `rollback_source_trajectory()`** walking `parent_id` lineage (`skill_bank.py:231`).
   - Worse, `_deduplicate_and_store()` (`pipeline.py:575-596`) merges cosine-similar (`>0.85`) new skills into existing skills in-place by unioning `source_trajectory_ids` and incrementing `revision += 1` **without saving a pre-merge snapshot**. If a poisoned batch merges into an established clean skill, reverting that batch's taint cannot cleanly restore revision `r-1`.
   - Furthermore, `_native_evaluator_rejection()` (`pipeline.py:47-48`) is a complete no-op for standard `EpisodicStore` trajectories lacking `"evaluator_provenance"`, and `_warn_scan()` (`pipeline.py:607-614`, `src/security/skill_scan.py`) is strictly warn-only (`# never alters accept/reject`).
3. **Gap M3 — Readiness Pool Threshold (`M-11a`):**
   - `M-11a` already properly supersedes any heuristic ~50–100 source count: `memory-program.md:49-56, 80-94` explicitly guards headline distillation behind `>=2,000` diverse post-reseed real-traffic trajectories (not the current 99.9%-success eval/external stub pool) and mandates M-25c/d arm-labelling + M-23 student-side A/B gating. Fixing Gaps M1 and M2 (`DA-X3-2`) ensures that when `M-11a` executes, every distilled skill carries 100% lossless batch provenance, a `distillation_run_id`, and atomic trajectory/batch rollback.

---

## 6. Derived-Actionables Ledger

All three items are **zero-inference, code-only, non-Vidya, smoke-testable** engineering tasks grounded strictly in verified primary sources (`X3-03`, `intake-268`/`2619`–`2621`/`3112`) and audited local code (`epyc-root @ a62196d4bf54`, `epyc-orchestrator @ 5cdf65bf7383`).

| Action ID | Proposed Handoff Box ID | Target Handoff | Class | Grounding Sources | Scope & Done-When Criteria | Est. Effort |
|---|---|---|---|---|---|---|
| **DA-X3-1** | `CANVAS-SPEC10-CONFORMANCE-1` | `handoffs/active/engineering-hygiene-backlog.md` (cross-ref `memory-program.md`) | `[non-inference]` | `X3-03` (`obsidianmd/jsoncanvas @ 456f843c`, `spec/1.0.md`) + `epyc-orchestrator @ 5cdf65bf7383` (`src/canvas_export.py`, `src/canvas_import.py`) | (1) Deduplicate shared `HypothesisEvidence`/`Symptom`/`Mitigation` node IDs in `export_hypothesis_graph`/`export_failure_graph`; (2) add Spec 1.0 `file`/`subpath`/`url`/`background`/`backgroundStyle` to `CanvasNode`, restrict `label` to `group` nodes, add optional `fromEnd`/`toEnd` to `CanvasEdge`; (3) eliminate `export_hypothesis_graph` grid overlap (`start_x=300..1150` vs `start_x=700`) and fix stale force-directed docstring; (4) tighten `validate_canvas_schema()` for strict `int` (non-`bool`), node `type` enum + type-required fields, side/end enums, `#`-prefixed `subpath`, and `canvasColor`. Done when pytest suites in `tests/test_canvas_export.py` and `tests/test_canvas_import.py` cover shared-node dedup, non-overlapping bounds, all 4 node types, and strict Spec 1.0 rejection cases. | ~0.5 eng-day |
| **DA-X3-2** | `SKILLBANK-PROVENANCE-ROLLBACK-1` | `handoffs/active/memory-program.md` (`EVL-10`, Track `memory-program`, pre-`M-11a` hygiene) | `[non-inference]` | `X3-01` (poison-amplification lens, corroborated by `intake-2621`/`intake-3119`) + `epyc-orchestrator @ 5cdf65bf7383` (`orchestration/repl_memory/distillation/pipeline.py:511-513`, `skill_bank.py`) | (1) Remove `[:10]` truncation in `DistillationPipeline._raw_to_skill()` so all `DEFAULT_BATCH_SIZE=20` trajectory IDs are recorded losslessly; (2) add backward-compatible `distillation_run_id` / `batch_id` column on `skills` + `skill_revisions` pre-merge snapshot table in `skill_bank.py`; (3) add `SkillBank.find_by_source_trajectory(task_id)` and `SkillBank.rollback_source_trajectory(task_id, cascade_lineage=True)` (deprecating solely-derived skills + `parent_id` descendants and restoring pre-merge snapshots on merged skills). Done when unit tests prove a poisoned trajectory at batch index 15/20 is 100% traced and cleanly rolled back across both new and cosine-merged skills. | ~0.5–1 eng-day |
| **DA-X3-3** | `WIKI-LINT-NONVIDYA-STALENESS-1` | `handoffs/active/knowledge-pipelines.md` (`PIP-04`; cross-ref `UTM-SAG-CITATOR-AND-EXPANSION-1` in `memory-program.md`) | `[non-inference]` | `intake-268`, `intake-2619`–`2621`, `intake-3112`, `intake-3119`, `X3-01` + `epyc-root @ a62196d4bf54` (`.claude/skills/project-wiki/scripts/lint_wiki.py`, `wiki.yaml`) | (1) Add `wiki_staleness` pass in `lint_wiki.py` comparing `wiki/*.md` mtimes against newer sources in `wiki/source_manifest.json` using `wiki.yaml` `aging_days: 14` / `stale_days: 30` (and retire stale `wiki/.last_compile`); (2) add quarantine-safe non-Vidya `overturned_intake_citations` pass scanning `wiki/*.md` against `research/intake_index.yaml` `verification: dive-overturned` / `claim_corrections[].effect == 'overturned'` (replacing quarantined `vidya cite-check` subprocess); (3) add `--wiki-diff-brief` summary from `source_manifest.json` `last_touch`. Done when `tests/skills/test_project_wiki_lint.py` passes with zero Vidya imports/subprocesses and catches stale wiki pages + overturned-intake citations. | ~0.5 eng-day |

---

## 7. Dive-Surfaced Sources List (for Sweep 2 Triage)

All candidates below were verified **absent** from `/workspace/research/intake_index.yaml` on 2026-11-30. Because Cluster X3 is a PKM/tooling ecosystem cluster rather than a kernel/model cluster, **no P0 candidates** were surfaced; priorities are honestly calibrated so Sweep 2 stays focused.

| Priority | Title | URL | Surfaced From | Already in Index? | Recommendation & Rationale |
|---|---|---|---|---|---|
| **P1 (optional)** | `obsidianmd/eslint-plugin` (`eslint-plugin-obsidianmd`) | `https://github.com/obsidianmd/eslint-plugin` | `X3-06` (`README.md:63`, `package.json:20`, `AGENTS.md:38`) | No | **Monitor / Sweep-2 low-cost inspect only if Obsidian plugin work is planned.** Official AST lint rules enforcing Obsidian local-only/security/API hygiene. |
| **P2 (optional)** | `PyJSONCanvas` (Python JSON Canvas 1.0 library) | `https://pypi.org/project/PyJSONCanvas/` | `X3-03` (`docs/apps.md:32`) | No | **Quick spec-cross-check reference for `DA-X3-1`.** Inspect only if implementing `CANVAS-SPEC10-CONFORMANCE-1` wants a third-party schema reference; do not add a runtime dependency when `src/canvas_export.py` is 689 LOC self-contained stdlib JSON. |
| **P2 (knowledge-only)** | Steph Ango — *"File over app"* & *"How I use Obsidian"* | `https://stephango.com/file-over-app`, `https://stephango.com/vault` | `X3-03` (`readme.md:5`), `X3-02` (`Readme.md:3`) | No | **Skip in Sweep 2 (low ROI).** Conceptual design essays underlying `jsoncanvas` and `kepano-obsidian`; zero empirical claims or code artifacts. |
| **SKIP (cosmetic)** | `kepano/obsidian-minimal-settings`, `kepano/obsidian-hider`, `kepano/flexoki-obsidian` | `https://github.com/kepano/obsidian-minimal-settings`, `https://github.com/kepano/obsidian-hider`, `https://github.com/kepano/flexoki-obsidian` | `X3-07` (`README.md:58-59`), `X3-08` (`README.md:36`) | No | **Explicitly SKIP in Sweep 2.** Cosmetic UI/theme companions to already-`not_applicable` entries `X3-07` and `X3-08`. |
