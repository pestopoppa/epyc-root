# Operator rulings ledger

Git-backed, verbatim record of operator decisions (pattern: gbasin/rulings, MIT; intake-5096). Distinct from agent memory
(MemRL/SkillBank), which paraphrases: a ruling is the operator's **exact words**, never rewritten.

## Format
One file per ruling: `RULING-YYYYMMDD-NNN.md`, YAML frontmatter then optional prose notes.

| field | meaning |
|---|---|
| `id` | `RULING-YYYYMMDD-NNN`, equals filename stem |
| `date` | ISO date of the ruling |
| `status` | `active` \| `superseded` \| `revoked` |
| `question` | what the operator was asked |
| `options_shown` | list of options presented |
| `verbatim` | operator's exact words |
| `source_pointer` | where it was said |
| `supersedes` | optional list of ruling ids this replaces (acyclic) |
| `content_sha256` | optional; sha256 of canonical verbatim+question+options_shown |

`verbatim`, `question`, `options_shown` are immutable after the adding commit. Changing a decision = new ruling with
`supersedes`; set the old one's `status: superseded` (status/supersedes edits are allowed, the immutable block is not).

## CLI (`scripts/handoffs/rulings_ledger.py`)
- `check [--dir=D]` — schema, supersedes graph, filename/id, and git adding-commit integrity (uncommitted files pass as `untracked`).
- `resolve FILE...` — fail on any cited `RULING-*` id not in the ledger.
- `show ID...` — print a record.

## Lint
`task_lint.check_ruling_citations(text, rulings_dir, resolved=False)` is diff-scoped and non-retroactive: apply it only to
boxes a change touches. Citing a ruling id counts as an issued authorization.
