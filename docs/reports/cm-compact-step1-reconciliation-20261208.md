# CM-COMPACT Step 1 reconciliation (2026-12-08, offline, zero inference, HEAD bfb53587)

## Verdict
Both numbers are correct and reproduce today. They share one denominator and measure two **different treatments**.
- `-55.36%` is the `codemode_prompt_compact` flag: system, static tools, selected stubs and rules are all compacted.
- `-17.01%` is the `compact` arm: only the selected-tools block is swapped for a name + description catalog.

The user-facing name `C3_compact` does not exist in code; e9cef6fc's arm is called `compact`.

## Side by side
| | M1 (37d06ddd) | M2 (e9cef6fc) |
|---|---|---|
| Script | `measure_cm_compact_tokens.py` | `compact_prompt_audit.py` |
| Treatment | C3 + `ORCHESTRATOR_CODEMODE_PROMPT_COMPACT=1` | arm `compact` (C3 env, `compact_catalog()` block) |
| Prompt scope | whole turn-0 root prompt | whole turn-0 root prompt |
| Tasks | 66 (seeds 0,1,2) | 66 (seeds 0,1,2) |
| Tokenizer | Qwen3-4B-Instruct-2507 `tokenizer.json` | same file for this re-run (CLI argument) |
| Baseline total / mean | 116,212 / 1,760.79 | 116,212 / 1,760.79 |
| Compact total / mean | 51,883 / 786.11 | 96,442 / 1,461.24 |
| Delta total / mean | -64,329 / -974.68 | -19,770 / -299.55 |
| Cut (mean of per-task %) | 55.36% | 17.01% |
| Cut (ratio of totals) | 55.36% (55.355) | 17.01% |

The aggregation methods differ between the scripts but agree to within rounding, so they are not the cause.
Per task: baseline mismatches between the scripts 0/66; M1 re-run vs its Dec 1 receipt mismatches 0/66.

## Per-task mean token components
| Component | Baseline C3 | Flag (M1) | Catalog (M2) |
|---|---|---|---|
| system | 74 | 40 | 74 |
| static tools text | 292 | 100 | 292 |
| selected-tools block (stubs / catalog) | 455.82 | 252.14 | 157.27 |
| rules | 799 | 254 | 799 |
| state | 15 | 15 | 15 |
| task | 94.97 | 94.97 | 94.97 |
| instruction | 10 | 10 | 10 |
| **total prompt** (encoded whole) | **1,760.79** | **786.11** | **1,461.24** |

("static tools text" is the tools section minus the separately encoded selected block.)

Savings, M1: rules 545 + selected block 204 + static tools 192 + system 34 = 975.
Savings, M2: selected block 299 only. The rules (799, the largest section) are untouched.
M2 can only touch the selected block, because the builder appends that block to the static text (`_selected_tools_or`). Its ceiling is 456/1,761 = 25.9% even with an empty block.

M2's block is smaller than M1's (157 vs 252) because it drops the signatures and types. That is a behavioral risk: the model may need extra `describe_tool` turns (it is bound in the offline REPL).

## Which number counts for the >=25% / <10% rule
- The denominator is not in dispute: the full C3 turn-0 prompt, 116,212 tokens.
- The handoff defines Step 2 as "C3 vs C3+compact". My reading is that the treatment is the production flag `codemode_prompt_compact` (default off, on the autopilot surface), so M1 is the Step-1 figure to cite. M2 describes a separate catalog-only variant.
- Neither figure decides Step 2. Both are turn-0 only, with MockEmbedder picks. Later turns add output and turn memory, which should dilute the percentage.
- The handoff does not say which token count the gate reads in Step 2. Recommended, to predeclare before the run: per-episode summed `in_tokens`, ratio of totals over the pairs, including any extra discovery turns. This could land well below 55%.

## Coexist or duplicate?
They coexist at HEAD and overlap in purpose, but are not duplicates. The flag lives in `src/prompt_builders` (production path). The `compact` arm lives only in the benchmark harness. They are not stacked in either measurement.

## Bug found and fixed (uncommitted)
`arms.py` `_ALL_FLAGS` omitted `ORCHESTRATOR_CODEMODE_PROMPT_COMPACT`, so an ambient value leaked into every arm, C3 included.
- Before: with the flag exported, the audit on seeds 0,1 read 34,590 -> 30,372 = 12.19% (both sides contaminated).
- After: with the flag exported, seeds 0,1,2 read 116,212 -> 96,442 = 17.01%.
- It did **not** cause the 55 vs 17 gap. Neither recorded number was contaminated, as both reproduce with a clean environment.
- Test added to `tests/unit/test_codemode_compact_prompt.py`. 44 tests pass across it, `test_cm_compact_tokens.py` and `test_codemode_ab_v2.py`; ruff is clean on the two changed files.

## Step 2 recommendation
Run **C3 vs a new arm `C3_compact` = C3 env + `ORCHESTRATOR_CODEMODE_PROMPT_COMPACT=1`**, 35B and 27B, 30 pairs per arm. Do not run the existing `compact` arm as the treatment.

**This arm does not exist yet, so Step 2 is not ready to launch.** With the leak fixed, exporting the flag no longer reaches any arm. Needed first:
1. `arms.py`: add `C3_compact` to `ARM_ENV`, `ARMS` and `REPL_ARMS`.
2. `arms.py`: treat it like C3 everywhere arm names are tested: `v2` and `max_turns`, the selector-variant map, name repair, the pick/bind branch (with `render_tools_block`, not `compact_catalog`).
3. `score_v2.py`: add the `C3_compact` vs `C3` contrast with the 25% / 10% token rule and an "equal success" margin. I saw no such contrast in `CONTRASTS_V2`. `smoke_check_v2.py` `V2_REPL` should include the arm.
4. Run with `run_probe.py --arms C3,C3_compact`; run both arms fresh in the same booking.

Scratch outputs (per-task JSON): `/mnt/raid0/llm/tmp/w24b-run/` (`components.json`, `a_0,1,2.json`, `m_0,1,2.json`).
