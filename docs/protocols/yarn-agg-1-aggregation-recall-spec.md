# YARN-AGG-1: Aggregation and Recall Arms for the YaRN Gate

Status: specification only. Zero inference. No data is downloaded by this document.
Source: `handoffs/active/long-context-program.md`, YARN-AGG-1 entry (lines 198-215).
Owner: S3. Runs per arm require their own window.

## 1. Scope

This spec defines the aggregation and recall arms that sit beside the needle cells in the YaRN gate. It covers:

- Two model arms, compared at native and beyond-native lengths.
- Four evaluation groups: (1) Oolong-synth, (2) HELMET recall and RAG, (3) LongBioBench, (4) the served-tokenizer length binning rule.

## 2. Arms

| Arm | Meaning | Comparison |
|-----|---------|------------|
| A0 | Baseline configuration | Reference for A1 |
| A1 | Candidate configuration | Must not fall below A0 minus a margin inside the native window |
| CN | Context at native length | Reference for CY2 |
| CY2 | Context beyond native length | Report-only unless a margin is pre-declared |

### 2.1 Non-regression rule (A1 versus A0)

- Applies only inside the native window.
- Pass condition: A1 score >= A0 score - M_native, where M_native is the pre-declared margin.
- **Open pin:** the source handoff says "a pre-declared margin" but does not give its value. M_native must be filed in this document, with its numeric value and rationale, before any run. Until then, no native-window verdict may be issued.

### 2.2 Beyond-native reporting (CN versus CY2)

- Beyond-native results are reported, not gated, unless a margin is declared for them in this document.
- Any beyond-native claim must name the length bucket and the served tokenizer count (see section 6).

## 3. Group 1: Oolong-synth (counting and user questions)

- Lengths: 128K, 240K, 400K, 500K. Scored per length bucket.
- Metrics per bucket:
  - Attempted-rate: fraction of items where the model produced a parseable answer.
  - No-answer-rate: fraction of items with no answer.
  - Accuracy among attempted items, reported alongside the two rates above.
- Constant-relevant-amount control: HoloBench `info_amount`, held constant across lengths. This separates length effects from item-count effects. A drop at 400K is attributed to length only if the constant-`info_amount` control does not show the same drop.
- Source references: intake-2246 (Oolong-synth record), intake-2268 (HoloBench `info_amount` record).

## 4. Group 2: HELMET recall and RAG

- Evaluation repo: HELMET, pinned at commit `aeadacc6593e9a222a84b0660b186a4e23d2efda`.
- Endpoint: `--endpoint_url http://localhost:8080/v1/`.
- Tasks:
  - `ruler_niah_mk_2`
  - `ruler_niah_mk_3`
  - `ruler_niah_mv`
  - `json_kv`
  - `rag nq`
  - `rag hotpotqa`
- Lengths: 128K and 240K.
- Record for every run: the config file path and the `max_test_samples` value.
- Paper numbers are non-comparable. Do not cite published HELMET figures as baselines.
- Source reference: intake-2267 (HELMET record).

## 5. Group 3: LongBioBench

- Generator pinned at commit `dc6f6ed1aab5dd072f0837f3160a45beb4df8dbe`.
- Subtasks:
  - `standard`
  - `multi_standard` with 5 retrievals
  - `multi_standard` with 10 retrievals
  - `paraphrase`
- Tokenizer: the served model's tokenizer.
- Scoring: exact match.
- Haystack: coherent haystack. It replaces the neutral haystack used in earlier runs.
- Source reference: intake-2309 (LongBioBench record).

## 6. Group 4: Served-tokenizer length binning rule

1. Nominal lengths are not valid length labels. The generator sized contexts with a GPT-4 tokenizer.
2. Re-tokenize every context with the served model's tokenizer.
3. Record the real `prompt_n` for each context.
4. Bin every cell by measured `prompt_n` only.
5. Refuse to label any cell "native" or "beyond-native" from its nominal length. If `prompt_n` is missing, the cell is unlabeled and excluded from gate verdicts.

Source reference: intake-2281 (tokenizer record).

### 6.1 Operator-visible step: Oolong-synth fetch

This step is documented here and is not executed by this spec.

- The full oolong-synth dataset is a 12 GB download, about 25 minutes at the unauthenticated rate.
- Fetch only the length subsets used by Group 1 (128K, 240K, 400K, 500K).
- The operator runs this fetch as a visible, separate step, logs the subset sizes, and then re-measures token counts with the served tokenizer under section 6.
- No fetch is performed as part of writing or reviewing this spec.

## 7. Acceptance for this spec

- Arms, pins, margins and binning rule are filed in this document (section 2.1 M_native value is still open).
- The data subset fetch and its measured token counts are completed by the operator, outside this document.

## 8. Open items

- M_native: numeric non-regression margin for A1 versus A0 inside the native window. Not yet declared.
- Any beyond-native margin, if CY2 is to be gated rather than reported.
