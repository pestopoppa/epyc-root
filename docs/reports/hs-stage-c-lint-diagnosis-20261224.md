# HS-STAGE-C lint canary

At `78288fe38`, **40/513 = 7.797271%** pass. The scratch copy passes **42/513 = 8.187135%**. The report CLI needs explicit Markdown paths. With no paths it emits no results. Both runs passed every Markdown file recursively under the respective active directory to the same linter.

## Failures by effective report class

| Class | Open | Pass | a | b | c | d | e | f | h | s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| non-inference | 49 | 21 | 11 | 0 | 0 | 1 | 12 | 4 | 4 | 0 |
| inference | 411 | 7 | 19 | 0 | 335 | 26 | 199 | 87 | 33 | 364 |
| operator-decision | 24 | 0 | 2 | 0 | 0 | 6 | 12 | 4 | 24 | 0 |
| blocked-external | 29 | 12 | 2 | 0 | 0 | 3 | 14 | 3 | 3 | 0 |
| **Total** | **513** | **40** | **34** | **0** | **335** | **36** | **237** | **98** | **64** | **364** |

Boxes can fail multiple rules. The JSON includes a second breakdown by the literal class tag. The linter can recategorize `[operator-decision]` when it finds work following authorization or no pending choice. There are 389 literal `[inference]` tags and 411 effectively inference boxes. Rule c is the inference identity rubric and s checks for sufficiency/stop-rule language.

## Why the canary declined

The Dec 21 progress entry records **135/594 = 22.727273%** after its working-tree cleanup. Replaying the committed Dec 21 cleanup snapshot `b834ce02e` with the same recursive scope and current path resolution yields **131/587 = 22.316865%**. The seven-box denominator difference remains unreconciled. The two linter source files are identical between that commit and HEAD.

The principal drop is the Dec 24 sweep `0f5686c0d`. Its parent replay gives **126/562 = 22.419929%**, and the sweep gives **48/535 = 8.971963%**. Of 534 matched open boxes, 72 changed from pass to fail and seven from fail to pass. Thirteen prior passes were among the unmatched old boxes. Later commits shrink 535 to 513 and remove eight passes overall. Matching uses the normalized header and then a unique ID within the file. The raw counts do not depend on matching.

The sweep introduces **231 open headers with `[inference]`** in the diff, which includes the 113 splits described in the commit. Removing just the new tag on those 231 post-sweep blocks, with triage prose and all other text fixed, changes **2 passes to 57**. Explicit tagging introduces **141 rule-c failures and 139 rule-s failures** in this cohort. These overlap. Some rows already inferred as inference or would fail for another reason. The counterfactual isolates the tag effect, while the actual sweep comparison also includes edits, other class tags and closures.

## Mechanical lift and remaining gap

The dry run proposed five edits across three files. Two existing AMD-upstream outcome statements now also appear verbatim in a labeled completion field, clearing rule a. Three completion-label normalizations leave their report verdicts as they were. A second run yielded an empty diff. Checkbox counts, effective classes and all failures other than those two rule-a findings matched in the CLI reports.

The script handles explicit completion labels, literal gate declarations and narrowly identifiable trailing historical receipts. It keeps existing prerequisites and routes ambiguous prose to owner review by leaving the text in place. A missing gate field alone does not establish that the task has zero prerequisites. `NEEDS-OWNER` changes dispatch state and does not clear a report failure. Missing inline owner metadata alone does not establish that a box is an unowned draft. No owner, gate, identity or stop-rule commitments were inferred for this run. Review any affected brief bindings before deployment because normalizing a headline can change its hash.

**APPLY_MECHANICAL_LIFT** for the two recovered passes and the field cleanup. Reaching 45% requires **231 passes**, leaving **189** after the lift. Even if every other failure could be cleared, holding the current 364 rule-s findings fixed caps the result at **149/513 = 29.044834%**, so at least **82** currently s-failing boxes need genuine stop-rule recovery or authoring to hit the threshold. With both c and s fixed in place, the ceiling is **128/513 = 24.951267%**. Owners should review existing evidence and classification, then supply missing experiment identity and stopping criteria where applicable.

Next: handoff owners review the patch and resolve the inference identity and stop-rule gaps.
