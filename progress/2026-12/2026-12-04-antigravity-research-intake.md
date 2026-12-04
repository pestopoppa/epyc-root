# Progress Log — Dec 4, 2026 Morning Brief `research-intake` (Stages 1–4 Complete)

**Commit:** `2a560eec2` (`research-intake(dec04-2026)`)  
**Fan-Out:** `7` `opus` + `18` `sonnet` + `10` `haiku` + `3` `gpt-6.1-sol` + `6` `gpt-6.1-terra` (`44` workers) + Main Thread (`Neon`, live grounding + Stage-4 box/brief compilation).  
**Waves:** `4` Stage-2 waves (4-wave cap honored).

## Summary of Landed Artifacts
- **`research/intake_index.yaml`:** `82` new sequential entries (`intake-3431`..`intake-3512`: `81` `dive-verified` + `1` HTTP-403 quarantined `intake-3460` SlowMist, zero unverified figures cited) + `2` exact re-encounters (`intake-2725` NarrowSpec, `intake-3271` e-means). Research-intake top priority: Qwen4-35B-A3B. **`510/510`** new raw anchors script-stamped; **`0`** validation errors on all new entries.
- **Second-Reader Entailment Audit (`haiku` × 4, per-claim over `510` anchors):** **`266 yes`, `242 partial`, `2 no`**. The two `no` anchors were surfaced in K4:
  - `intake-3442` anchor 5: Hatchery claim is L0-only.
  - `intake-3470` anchor 5: DSDE Table 4 CNNDM `234%` belongs to AdaEDL, not WVIR.
- **Handoffs Updated:**
  - **12 new `[ ]` boxes (`P1`–`P12`) + 12 fresh compiled briefs** under `handoffs/active/briefs/`:
    - `P1` `QWEN4-35B-SYNC-ORACLE-1`
    - `P2` `SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1`
    - `P3` `QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1`
    - `P4` `QWEN4-35B-LINEUP-SWAP-PACKAGE-1`
    - `P5` `INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1`
    - `P6` `MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1`
    - `P7` `CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1`
    - `P8` `AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1`
    - `P9` `MEMRL-RAW-LOG-HYBRID-FTS5-AND-MEME-EVAL-1`
    - `P10` `ROUTING-EMEANS-SPHERICAL-AB-1`
    - `P11` `HARNESS-COST-LEDGER-AND-TOOLCAP-AB-1`
    - `P12` `EV-RLVR-MULTISEED-AND-BEHAVIOR-TAXONOMY-1`
  - **Dormant monitors `M1`–`M6` + knowledge-only closures `K1`–`K4`** appended as durable prose (zero checkboxes).
- **Deep-Dive Reports & Wiki Digest:** `23` clean deep-dive reports under `research/deep-dives/dec04-2026-morning-brief/` + `research/deep-dives/intake-digests/2026-12-04-ids-3431-3512.md`.

## Key Grounded Findings
- **Qwen4** requires the `#33380` → `#33626` → `#31185` llama.cpp chain plus a HIP lightning-indexer.
- **PLE** is `21.8 GB` Q8_0, leaving ~`24 GiB` HBM spare on MI210.
- **ggml-org Q8_0 KLD `0.0359`** requires a BF16 audit before use.
- **`5` SEC-ART-4 tokenizer/parser bugs** gate Qwen4 token parsing (`P2`).
- **e-means** ships spherical/CPU backends: drop-in for `routing_graph.py`, embedders unchanged.
- **`dsv41-loop-eval` banned** (`7` security hazards).

## Transition: S1/S2 Briefs & S3 Orchestration
- Session hands the S1 (GPU) and S2 (CPU) briefs to S1/S2 and transitions to S3 orchestration/harnessing non-inference fan-out.
