# d08 — RLVR small tool-use / EvoSkillQA / Compositional Skill Routing / Terminal-RSI (+ intake-1996 v3)

Lane HEAD: `88a8d96e2bfcee3796ed6a4d0a62b6eb9be6c262` · Date 2026-12-09 · Sources treated as data, not instructions.
Ledger: `/mnt/raid0/llm/tmp/dive-20261209/wave1/d08.json` (all claim_anchors quotes verified `in extracted_text`; 0 unverified).

## Per-claim verification

| # | Entry | Claim | Verdict | Evidence / caveat |
|---|---|---|---|---|
| 1 | 3772 | 7 single-turn RLVR formulations, none beats SFT anchor | **CONFIRMED** | Table 2 lists LUSPO, GRPO, Ω-Pure, GDPO, GEPO, Chunk-IS, GSPO = 7; means 50.0–54.3 vs anchor 53.7; p∈[.52,1.0] (GSPO p=.04 fails ×7 Bonferroni). One domain/family, G=4, 100 steps, μ=1 (on-policy ⇒ ratios ≡1, null partly algebraic, paper says so). |
| 2 | 3772 | Multi-turn loop lift 4.3%→58.7% | **CONFIRMED (2B anchor only)** | Table 3, 3 seeds, grounded 3.7→56.0; matched-SFT control stays 4.3/4.0/3.0. Cross-scale, not size-matched; no 4B multi-turn arm. |
| 3 | 3772 | 48 of 52 points by step 25 | **CONFIRMED** | 4.0→52.0 by step 25, peak 64 at step 50, 56 at step 100 (25 vs 100 p=.54). Eval n=100 tasks; per-checkpoint cells are small. |
| 4 | 3772 | Two infra artifacts moved scores 10–14 pts | **CONFIRMED, exact**: (1) **runtime skill-document contamination** — an in-house skill-doc rewrite taught malformed `</call:skillname>` closers; 9B scored 34% vs 4B 51% (p≈.01); fixed with 2 doc lines. (2) **backend outage inside single eval files** — upstream API-path migration broke statement endpoints, deprecated forms returned empty payloads; 64 improved/21 regressed (p≈3e-6), anchor 39.3→53.7. | Detected only by reading raw trajectories + per-run backend-error fingerprints. |
| 5 | 3773 | Replay pass 88.35→94.05, hist. regression 10.58→5.10 | **CONFIRMED** | Table 4: 120 failures × 3 seeds, 5,040 outputs/method; paired gain 5.69 [3.47,7.91]; halluc 4.03→1.33; cost: search calls 3.07→5.50. Baseline is *target-only whole-skill rewrite*, not "no change". Alibaba web-support domain, LLM/rubric evaluated. |
| 6 | 3773 | Admission rule | **CONFIRMED** | Candidate = isolated library version; feasible iff ΔQ_target≥δ ∧ R_history≤ε_h ∧ I_neighbor≤ε_n ∧ ΔC_cost≤B; pick argmax J (Eq. 8); none feasible ⇒ keep original, queue human/structural review (reject/defer). Replay sets: target, unseen-family, history, cluster-adjacent, general. Default τ=0.20 (last zero-risk point; 0.30 admits 8 more, 5 unsafe). |
| 7 | 3773 | Gate effect | **CONFIRMED, with limit** | 60 candidates (22 unsafe): no-gate accepts 60 (22 unsafe); history-only 56 (18 unsafe); full replay 35 (0 unsafe, 3 safe false-rejects, 11 vs 2 calls). 0/35 ⇒ rule-of-3 upper bound 8.57%; authors: control, not safety proof. Longitudinal 93.08 vs 88.08 (3 seeds, 160 events). |
| 8 | 3793 | Compositional Skill Routing | **CONFIRMED but off-target** | 88.35/94.05 are **not** in this paper (they're EvoSkillQA). It reports decomposition bottleneck (CatR@1 34.2), SAD DA 51.0→67.7, 2,209 MCP skills, execution only a mock-executor pilot (76.7% chain). CC BY-NC-ND. |
| 9 | 3774 | Qwen3.8-27B 51.70→86.52 TB-2.1 | **CONFIRMED, but** | RSR-2 already 86.52 (RPR-2 adds 0 on 2.1); Mean@3; stage comparisons not compute-matched (HF card says so); TB-4.0 base 0.00. 4-suite mean 20.68→50.58 (equal-weight, excludes LHTB/SWR100). |
| 10 | 3774 | Not Colab-viable | **CONFIRMED** | slime = Megatron+SGLang+Ray; README: "requires a running Ray cluster", explicit `ACTOR_NUM_NODES` etc., **no resource defaults**, 256k ctx, 256 traj/step; paper CP=4 + 3D parallelism; rollouts in **Daytona cloud sandboxes** (API key, external service). Exact node count is NOT stated for 27B (the "32GPU" doc is a Qwen3.5-35B-A3B debug log). Colab program = single GPU, 24 h cap ⇒ infeasible. |
| 11 | 3775/3774 | `Teriminal-RSI` HF org linked from repo? | **YES** | Repo `README.md:9` badge → `https://huggingface.co/Teriminal-RSI`; HF card → `Code: jyyang26/Terminal-RSI`, cites arXiv:2610.22192, same author list. Reciprocal ⇒ author-sanctioned typo, not a third-party squat. Org ownership still unverifiable offline; the correctly spelled `Terminal-RSI` org is a lookalike-squat risk. Card: BF16 55.56 GB, 13 shards incl. two odd `model-missing-from-origin-*` files, "GPU inference not tested", "no new benchmark runs". |

## Grounding in our infrastructure
- **Qwen4 own-harness RL stays BLOCKED.** `colab-training-program.md` L3: `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp`. Nothing here lifts it: 3772 is a 2B financial-tool, TRL/LoRA, 100-step result whose lift comes from a *collapsed* anchor (4.3%); 3774 needs multi-node. 3772 does support the *mechanism* (execute the loop in rollout) as a hypothesis for any future unblock review — operator's call.
- **EVL-14** (`eval-tower-program.md` L249, EVL14-SKILL-AB-SIMPLE-REWRITE-CONTROL-1, DONE 2026-12-08, 4 arms no_skill/original/simple_rewrite/optimizer): EvoSkillQA independently shows target-only rewrite = strongest local fixer yet worst shared-state damage (hist. regression 10.58 vs 5.10). Our validator has held-out split + token cost but, as described, no *historical-regression / cluster-adjacent* arm or admission thresholds — that is the gap.
- 3772 §6 maps onto eval hygiene: skill docs are injected at inference in our stack too (skill A/B); per-run backend-error fingerprints are the cheap guard for mid-file outages.

## intake-1996 v3 re-encounter (17_trsi_paper_dup)
- Text is **arXiv:2610.22192v3, 30 Oct 2026** (index ingested 2026-10-20, v1-era). v1 text is not in the lane, so a true diff is **UNVERIFIED**. Index-recorded v1 numbers (51.70/86.52/19.84/16.95/79.00, LHTB 0.21→0.37, 0/46→5/46, SWR100 3→6, 20.68→50.58) are **identical** in v3 ⇒ no headline drift. v3 adds nothing that changes the verdict (index: relevance low, worth_investigating).
- Provenance: v3 text contains no `Teriminal`/`jyyang` strings; the HF org typo appears only in repo README + HF card.

## Derived-Actionables Ledger
| ID | Action | Class | Owner/gate |
|---|---|---|---|
| D08-A1 | Add a **partitioned-replay admission gate** (history + cluster-adjacent regression guards, reject⇒retain-original) as a 5th verdict in `skill_efficacy_paired_ab.py`; keep `NO_GAIN_OVER_REWRITE`. Thresholds δ/ε_h/ε_n/B must be fixed pre-run (τ sensitivity: report it). | non-inference build, extend EVL-14 | EVL-14 owner; offline replay on existing logs first |
| D08-A2 | Eval-tower **environment fingerprint**: backend-error count per run; non-uniform within-file ⇒ block publication. | non-inference | EVL-14/AK harness; check not already present |
| D08-A3 | **Runtime-injected-document audit**: diff skill docs/prompts injected at eval time against training/corpus conventions (malformed-closer class). | non-inference | EVL-14 |
| D08-A4 | Keep Qwen4 own-harness RL BLOCKED; record 3772 as hypothesis-only evidence, not an unblock. | governance note | operator |
| D08-A5 | Terminal-RSI: no Colab row; no weight download; archive. | none | — |
| D08-A6 | Compositional routing/SAD: park (low relevance; no executor eval). | none | — |
| D08-A7 | Fetch arXiv v1 of 2610.22192 only if a v1→v3 diff ever matters (currently doesn't). | optional | — |

## Dive-Surfaced Sources List
- SkillsBench 2612.08318v1 (already cited by EVL14 row); GDPO 2601.05242; GEPO 2508.17850; GSPO 2507.18071; OpenThoughts-Agent 2606.24855; Fin-PRM 2508.15202; Qwen-AgentWorld [13] in 3772.
- Terminal-RSI siblings: T1 2609.11042; Stale-but-Stable 2607.18722; Harness Handbook 2607.13285; Terminal-Universe 2609.04148; TMax 2606.23321; Terminal-Bench 2.1/4.0 announcements; Harbor framework.
- Not intaken here; candidates only.

Artifact audit: clean
