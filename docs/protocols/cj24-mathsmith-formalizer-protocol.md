# CJ-24 — MathSmith-HC Formalizer vs Raw-Problem Evaluation Protocol

Status: PRE-REGISTERED (draft for owner ratification before any run)
Handoff reference: `handoffs/active/benchmark-suites.md`, item CJ-24 (line ~594)
Scope: this document specifies the evaluation only. It does not change any handoff row.

## 1. Objective and decision question

Does formalizing a math problem with MathSmith-HC before solving improve answer accuracy, and does the benefit grow as difficulty rises?

Pre-registered difficulty gradient (expected ordering of problem hardness): **AIME > OlympiadBench > MATH-500**.

Primary hypothesis H1: the paired accuracy delta (Arm B minus Arm A) is larger on AIME than on OlympiadBench, and larger on OlympiadBench than on MATH-500.

## 2. Suites and exact item denominators

| Suite | Items | Composition | Role |
|---|---|---|---|
| `aime` | **60** | AIME 2024 (30) + AIME 2025 (30) | Hardest tier |
| `olympiadbench` | **674** | OlympiadBench math split, as registered in the suite | Middle tier |
| `math500` | **500** | MATH-500 subset | Easiest tier, gradient anchor |

Denominators are fixed. Every item in each suite is scored; no item is dropped after the run starts. Items that fail to load or are malformed are counted as **incorrect** and reported separately (see §6). Total items per (arm, solver) = 60 + 674 + 500 = **1,234**.

## 3. Arms

- **Arm A (baseline):** raw problem text is given to the solver, which produces a final answer.
- **Arm B (formalized):** MathSmith-HC rewrites the raw problem into a formalized statement; the solver receives only the formalized statement and produces a final answer.
- **Gate:** Arm B may execute **only after the HC contract probe reports PASS**. If the probe fails or has not run, Arm B is not executed and the protocol result is recorded as "B blocked", not as a negative result for formalization.
- Arm A and Arm B use identical solver prompts, decoding settings, answer-format instructions and token budgets. Only the problem text differs.

## 4. Solvers

1. `Qwen2.5-Math-7B`
2. `Qwen3-8B`
3. Current production worker (Qwen4-35B-A3B / active champion). The exact model identifier and build hash are recorded in the run manifest at run time.

Decoding is fixed for all arms and solvers: temperature 0 (greedy), a single sample per item (pass@1), and a per-item maximum generation budget recorded in the manifest. Items that hit the budget without a final answer are scored incorrect and counted in the timeout denominator (§6).

## 5. Pipeline and per-item procedure

For each item `i` in each suite, for each solver `s`:

1. Arm A: `solver(s, raw_problem_i) -> answer_A(i,s)`; record solver tokens, wall-clock latency.
2. Arm B: `formalizer(MathSmith-HC, raw_problem_i) -> formal_i`; record formalizer tokens and latency. Then `solver(s, formal_i) -> answer_B(i,s)`; record solver tokens and latency.
3. Score both answers with §6.
4. Write one row per (item, solver, arm) to the run manifest. Rows are append-only.

## 6. Grading

- **Method:** deterministic symbolic equivalence via `Math-Verify`. Gold answers are compared to the extracted final answer of each arm. No LLM judge is used for correctness.
- **Answer extraction:** the last `\boxed{}` expression, or the designated final-answer line if the prompt template requires one. The extraction rule is fixed before the run.
- **Denominator reporting:** every accuracy figure is reported with its full denominator and three explicit sub-counts per (suite, solver, arm):
  - `parse_fail`: no extractable answer, or Math-Verify cannot parse the answer;
  - `timeout`: the per-item grading or generation budget was exceeded;
  - `load_fail`: the item could not be loaded or the formalizer output was empty/unusable.
  All three are scored **incorrect** in the primary accuracy. Accuracy is reported as `correct / suite_denominator`, so the denominator never shrinks. Sub-counts are also reported so the reader can see how much of any gap is parse- or timeout-driven.
- **Asymmetry caveat:** `Math-Verify` comparison is not symmetric in its inputs. Gold is always the first argument. The grader is run single-threaded per process, as the eval-tower caveats require.

## 7. Metrics

Per (suite, solver):

1. **Paired accuracy delta:** `Δ = acc_B − acc_A` over the same items.
2. **Uncertainty:** McNemar's test on the discordant pairs (A-correct/B-wrong vs A-wrong/B-correct) for significance, and a **95% bootstrap CI** (10,000 resamples, items resampled as units, seed recorded) for Δ. The McNemar exact p-value is reported; the bootstrap CI is the primary uncertainty statement.
3. **Formalizer fixed overhead:** formalizer output tokens per item, reported as mean and distribution. The expected fixed overhead is ~300–500 tokens; a measured mean outside this range is reported as a finding, not a protocol violation.
4. **Solver tokens:** input plus output tokens per item, Arm A vs Arm B.
5. **Total pipeline tokens:** `formalizer_tokens + solver_tokens(B)` vs `solver_tokens(A)`, per item and in aggregate. The per-problem breakdown is mandatory; aggregate-only reporting is not acceptable.
6. **Total pipeline latency:** wall-clock from item start to final answer, Arm B vs Arm A, reported as median and p90.
7. **Wall-clock per correct answer:** total wall-clock for the arm divided by the number of correct answers in that arm.

Difficulty-gradient test (pre-registered): fit a logistic model on paired outcomes with arm, difficulty tier (AIME, OlympiadBench, MATH-500) and their interaction, clustered by item. The interaction contrasts test whether Δ changes across the gradient. Significance level 0.05, two-sided, no multiplicity correction across solvers; solvers are reported separately.

## 8. Predeclared GO / DROP decision rule

Evaluated per solver, in this order:

- **GO (formalization helps on hard problems):** on `aime`, the Δ 95% CI lower bound is > 0, **and** the total pipeline token cost is not greater than Arm A's, **or** the cost increase is within the formalizer overhead band and wall-clock per correct answer is not worse than Arm A.
- **DROP (formalization does not help):** on `aime`, the Δ 95% CI upper bound is < 0, **or** on `math500` the Δ 95% CI is entirely < 0 with no gradient effect.
- **CONDITIONAL:** any other outcome. Report as inconclusive and do not promote MathSmith-HC as a drafter or formalizer.

Gradient confirmation: H1 is confirmed only if the difficulty × arm interaction is significant in the direction AIME > OlympiadBench > MATH-500. A GO without gradient confirmation is recorded as "GO on AIME only", not as a general GO.

Overall decision: GO requires GO on at least the production worker **and** at least one of the two smaller solvers. Otherwise the overall result is CONDITIONAL or DROP as applicable.

## 9. Run manifest and reproducibility

Each run records: suite versions and item counts (must equal 60 / 674 / 500), solver model identifiers and build hashes, MathSmith-HC identifier, HC contract probe result, decoding config, token budgets, Math-Verify version, bootstrap seed and resample count, and the per-item append-only result rows.

## 10. Out of scope

- Changing solver prompts or decoding after the run starts.
- Using LLM judges for correctness.
- Dropping items after results are seen.
- Any edit to `handoffs/active/benchmark-suites.md` as part of this protocol.
