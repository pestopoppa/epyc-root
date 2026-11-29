# Scoped experimental matrix release for the selected 5b1 recipe

The six staged families use the repaired experimental 5b1 image and the joint settings carried on the two frozen Q38FN tasks. Actual publisher rehearsals returned exactly one refusal per spec: the absent operator runtime release. Root verified all six spec/log hashes and process retirement. No matrix row, smoke or native cell was launched.

| Family | Placement | Maximum cells |
|---|---|---:|
| A3B GPU resolution | MI210, CPU88–95/184–191 | 40 |
| 27B GPU grid | MI210, CPU184–191 | 62 |
| A3B GPU grid | MI210, CPU88–95/184–191 | 65 |
| A3B CPU grid | CPU0–95, t96 | 65 |
| Q38FN CPU grid | CPU0–95, t96 | 65 |
| VL30B CPU grid | CPU0–47/96–143, t48, interleave0,1 | 65 |

At most 362 cells include A/A controls and A3B resolution. The planning prior is 46.51 hours summed across families; the larger row-window maxima are bounds, not an ETA. Existing stop rules remain fixed. This authorizes experimental validation only. Production and registries remain unchanged.

The exact row prefix is `v11-signed-matrix-rebind-43fcf2f47665-`; staging SHA256 is `7aa68dd2d3be02992d9aab5ddebec42fb2254d1164dd131a597990535c664b18`. The six complete IDs and immutable specs are in the [archived review](../../artifacts/analysis/v11-currentboot-20261128/selected-5b1-followthrough/README.md). The proposal limits release to those six IDs and the listed VL placement. An operator runs the prepared review/apply helper from the private packet after reviewing the scope; agents do not create the operator artifact. The VL spec then receives that approved placement text and must pass final rehearsal before publication.

The operator-only rule is [holds.yaml](../../handoffs/active/holds.yaml#L173), enforced by the deployed publisher. Remaining publisher warnings are retained and include the stale generated box view, generator metadata and source-unproven append mode; the runtime source checks remain separate from a completed native test.

Next: operator approves or declines this exact runtime scope; campaign owner continues CPU attribution and signed accuracy independently.
