# Stage-2 / 2b worker contract (`stage2-quality/v1`)

The brief every Stage-2/2b depth worker gets, so a run does not have to rebuild the output schema by hand.
The rules are enforced by `scripts/audit_stage2_quality.py`. If this page and the auditor disagree,
the auditor wins. Launch workers only through `scripts/run_stage2_template.sh`.

## Run directory

`scripts/fetch_sources.py --manifest <m> --out-dir <run> --update-manifest` writes `manifest.json`,
`raw/`, `text/<id>.txt`, `meta/<id>.json` (sidecars from `scripts/vidya/html_sidecar.py`) and `extras/`.
Each worker writes exactly two files:

- `stage2/<worker>.json`, the machine record (skeleton below).
- `stage2/<worker>.md`, the reviewer prose, one section per assigned entry.

`receipts/<worker>_dispatch.json` and `receipts/<worker>_reads.json` belong to the coordinator and the
read tool. Workers never edit them.

## `stage2/<worker>.json` skeleton

```json
{
  "dive": "<worker>",
  "entries": [{
    "id": "intake-NNNN", "title": "...", "authors": ["..."], "source_type": "paper",
    "read_depth": "FULL", "verification": "dive-verified", "relevance": "high",
    "verdict": "worth_investigating", "notes": "...", "key_claims": ["..."],
    "claim_anchors": [{"claim_index": 0, "kind": "heading-and-hash", "locator": "§4.2 Table 3",
                       "quote": "<verbatim span>", "quote_sha256": "<sha256(normalized_quote)>",
                       "source_revision": "<meta effective_url>", "char_offset": 18234}],
    "claim_reviews": [{"claim_index": 0, "status": "CONFIRMED", "evidence": "§4.2 Table 3"}],
    "table_reviews": [{"table_id": "<meta tables[].id>", "finding": "..."}],
    "figure_reviews": [{"figure_id": "<meta figures[].id>", "finding": "..."}],
    "mechanism_outcomes": [{"mechanism": "...", "outcome": "adopt", "target_consumer": "...",
                            "evidence": {"path": "...", "symbol": "...", "revision": "<sha7>"}}],
    "decline_reasons": []
  }],
  "reencounter_notes": [{"id": "intake-MMMM", "note": "..."}],
  "actionable_ledger": [],
  "expansion_decisions": []
}
```

- `claim_reviews[].status` must be one of `CONFIRMED | OVERTURNED | PARTIAL | NOT-FOUND`.
- `mechanism_outcomes[].outcome` must be one of `adopt | monitor | covered | decline`.
- A `covered` outcome needs a symbol, a revision and an evidence mapping.
- Every data table and every result figure listed in the sidecar needs a review row.
- A FULL read needs at least `claims_min` distinct claims (`check_depth_budget()`).
- `source_type` must be one of `{"paper", "blog", "repo"}`. When merging into `intake_index.yaml`, map
  PRs, code, HF model cards, datasets and collections to `repo`.

## Report sections (`stage2/<worker>.md`)

Open each entry's section with `<!-- ENTRY: <id> -->` on its own line. The section runs until the next
delimiter. The depth floors (prose bytes and words) only count **prose**. These are excluded:

- lines starting with `>`, `|` or `#`, and rule lines;
- fenced code and JSON dump lines;
- long inline quotes and template boilerplate;
- any paragraph already counted for the same worker (duplicates count once).

The report total must be at least the sum of the per-entry floors.

## Read depth

Read through the receipt tool. Every chunk you read is logged.

```bash
python3 .claude/skills/research-intake/scripts/audit_stage2_quality.py --read-batch <run>/text/<id>.txt \
  --receipt <run>/receipts/<worker>_reads.json --worker <worker> --entry <id> --all
```

Without `--all`, continue with `--start-char <n>` (default chunk size 24000 chars) until the output
prints `COMPLETE`.

- **`read_depth: FULL`** needs a 100% chunk receipt and a source that is not a wrapper (abstract page or
  error page).
- **`read_depth: PARTIAL`** lists what was not read in `notes`. A PARTIAL on an assigned FULL unit needs
  an `approved_narrow_partial` waiver.
- When an entry is FULL, its notes and its report section must not use skip-admission phrases:
  "did not read", "didn't read", "skipped the section/table/appendix/results", "did not verify",
  "abstract-only", "only read", "not re-read", "unchecked results", "did not check".
  Any of these fails the entry as `FALSE_FULL_SKIPPED`.

## Anchors

- `quote_sha256` is the sha256 of `canonical.normalized_quote(quote)`.
- Each quote must re-find in the retained source. A claim with numbers must pass `numeric_agreement`
  (at least one claim magnitude appears in the quote).
- `source_revision` is exactly the sidecar `effective_url`. Any suffix fails the check as
  `source_unavailable`.
- Every CONFIRMED or PARTIAL claim on a `dive-verified` entry needs an anchor.
- On a tier >= 2 paper (`content_bytes > 500000`), the anchors must not all sit in the abstract or in
  the first 10% of the text (`ABSTRACT_ONLY_ANCHORS`). Spread them across the methods, results and
  appendix.
- A second reader checks the claim and quote pairs with `scripts/run_sc76_audit.py`
  (claim-grouped, so all quotes for one claim go in the same shard). Exit 0 requires `not_entailed == 0`.

## Special sources

- **JS-rendered HF collections:** the page text is empty. Read
  `extras/<id>__collection_api.json` instead, which lists the collection items.
- **GitHub PRs:** read `extras/<id>__pr.diff`. That file is the change; the PR page is only commentary.
- **`retained_pdf_unanchored`:** `raw_anchor_store` rejects `application/pdf`. A PDF may be read FULL
  from `text/<id>.txt`, but its custody stays unanchored:
  - `verification` stays `stage1-unverified` (promoting it fails as `UNVERIFIED_PROMOTION`);
  - no numeric proof is promoted into plans;
  - anchor any HTML companion instead.

## Expansion decisions (`expansion_decisions[]`)

Write one row per unseen GitHub/HF link whose `relationship` is `own` or `unknown`. This applies to
`worth_investigating` / `adopt_*` entries and to high/medium entries (before any downgrade).

```json
{"from_entry": "intake-NNNN", "candidate": "<url>", "normalized_id": "github:org/repo",
 "relationship": "own", "discovered_wave": 0, "decision": "skip",
 "skip_reason": "baseline_or_dependency", "predicate": "...", "expected": "...",
 "recheck_condition": "...", "evidence_locator": "§5 para 2"}
```

- `decision: expand` needs a `target_wave` (an int) or a `target_entry`.
- `decision: skip` needs a typed `skip_reason` from this list:
  - `already_expanded`
  - `baseline_or_dependency`
  - `duplicate_alias`
  - `unavailable`
  - `outside_authorized_scope`
  - `wave_cap_reached` (only at the cap, and it needs a waiver)
  - `concrete_technical_nontransfer`
- The initial Stage 2 is wave `k=0`. Expansion waves are `k=1..4` (`stage2b_max_waves: 4`).

## Declines and the live stack

- A decline whose only reasons are build cost or porting fails as `BUILD_COST_NOT_CONSTRAINT`. These
  reasons cannot stand alone: `no_port`, `wrong_vendor`, `cuda_only`, `fp4_only`, `no_code`,
  `no_weights`, `needs_kernel`, `build_cost`, `hold`, `unsafe_installer`, `already_exists_unmapped`.
  Unwritten code is a task, not a blocker.
- A high or medium decline needs `mechanism_outcomes` with a `target_consumer` and `evidence` for every
  mechanism.
- Ground stack claims in `references/stack_capabilities.yaml`, checked against the read-only views
  `/mnt/raid0/llm/views/{epyc-root-main,epyc-orchestrator-main,epyc-inference-research-main}`.
  - Never claim "no non-text / multimodal / layer-split workload". The inventory lists live vision,
    OCR, STT/TTS and layer-split consumers, and the claim fails `NEG_CAPABILITY_CONTRADICTION`.
  - A "noise" or "too costly" claim needs `noise_evidence` or `cost_evidence`.
