# Governance, evaluation rigor and harness research dive
Date: 2026-12-08 · lane_head: 204d5bb540ca46a5484b8304b159790418ef9de5
Sources: intake-3718 https://github.com/vtrivedy/skills/tree/main/skills/research-depth; intake-3719 https://matt.might.net/articles/phd-school-in-pictures/; intake-3720 https://arxiv.org/abs/2612.07908v1; intake-3721 https://arxiv.org/abs/2612.08318v1; intake-3722 https://arxiv.org/abs/2612.09311v1; intake-3733 inline:vtrivedy-explainability-hot-path

1. What decision could change? Which governance, skill, and routing controls merit a bounded local pilot?
2. What transfers to MI210/Zen 5? Compare the same task and model pools with hardware-specific cost accounting.
3. What overturns the headline? Matched held-out local trials, adversarial false-positive checks, or lower-tier model results that fail to reproduce the effect.

## Per-source verification
| Claim | Verdict | Exact Locator & Evidence |
|---|---|---|
| intake-3718: The repository page identifies a research-depth directory. | CONFIRMED | GitHub directory listing: “Breadcrumbs skills / skills / research-depth / Copy path Directory actions More options More options Directory actions More options More options Latest commit H” |
| intake-3718: The directory listing includes SKILL.md. | CONFIRMED | GitHub directory listing: “Top Folders and files Name Name Last commit message Last commit date parent directory .. SKILL.md SKILL.md View all files Footer &copy; 2026 GitHub, Inc. Footer” |
| intake-3718: The fetched directory page does not expose the skill contents. | NOT-FOUND-IN-SOURCE | Source text, main narrative; absence of skill body |
| intake-3719: The essay illustrates how reading research papers reaches the edge of knowledge. | CONFIRMED | Main text / abstract: “Reading research papers takes you to the edge of human knowledge: Once you're at the boundary, you focus: You push at the boundary for a few years: Until one da” |
| intake-3719: It depicts focused work pushing that boundary to make a dent. | CONFIRMED | Main text / abstract: “Once you're at the boundary, you focus: You push at the boundary for a few years: Until one day, the boundary gives way: And, that dent you've made is called a ” |
| intake-3719: It urges readers to retain the larger perspective. | CONFIRMED | Source abstract / main text; see raw text |
| intake-3720: The study uses agents proving formal conjectures in a shared library. | CONFIRMED | Main text / abstract: “We study a swarm of agents proving formal mathematical conjectures over a shared library and demonstrate that, given the right tools, agents can reliably self-g” |
| intake-3720: Operational peer governance uses five random jurors and a three-vote threshold. | CONFIRMED | Main text / abstract: “Jury vote 5 random peers (3 to pass), or 7 independent jurors Enforcement retract solution expel offender ban keyword any prover audits public announcement 2 3 ” |
| intake-3720: Human oversight determines rules and infrastructure. | CONFIRMED | Source abstract / main text; see raw text |
| intake-3721: The study compares three agentic optimizers, two simple rewriters and no skill across 375 runs. | CONFIRMED | Main text / abstract: “We compare three agentic optimizers (unguided, teacher-guided OPSD, and learned edit selection) with two simple rewriters and an agent with no skill, all using ” |
| intake-3721: Simple rewriters achieved 93% and 83% held-out passes; agentic optimizers each achieved 53%. | CONFIRMED | Main text / abstract: “The simple rewriters’ skills pass 93% and 83% of held-out tests, while each agentic optimizer passes 53% and removes the wrong rule in at most 50% of affected r” |
| intake-3721: The no-skill agent passed 97%; a weaker model reached 15% on original-task runs. | CONFIRMED | Source abstract / main text; see raw text |
| intake-3722: RouteMatrix evaluates 28 routers on 19 model pools across two coding benchmarks. | CONFIRMED | Main text / abstract: “It evaluates 28 routers on 19 model pools over SWE-bench Verified and Terminal-Bench 2 using real agent runs, reports both tasks solved and cost, and selects ev” |
| intake-3722: Routers are selected on training tasks and evaluated on held-out tasks over repeated splits. | CONFIRMED | Main text / abstract: “A router that used the task text would beat its own picks shuffled across tasks, a control that keeps each model’s share but not which task goes where. Almost n” |
| intake-3722: Shuffling assignments while preserving model shares is an instance-routing control. | CONFIRMED | Source abstract / main text; see raw text |
| intake-3733: The supplied distilled post advocates explaining work during execution. | PARTIAL | inline operator digest, bullets 1–4; original unverified |
| intake-3733: It argues that reconstructing context later costs compute. | PARTIAL | inline operator digest, bullets 1–4; original unverified |
| intake-3733: It proposes live interfaces to condense agent work for human review. | PARTIAL | inline operator digest, bullets 1–4; original unverified |

## Six operator-requested refinement mappings
The prompt requests six operator-proposed refinements but does not supply their actual wording. The following six are **candidate mappings for operator reconciliation**, not claims that these exact proposals were supplied or are in the GitHub skill. The fetched GitHub directory listing does not expose SKILL.md; no source-grounded attribution is possible.
1. Three framing questions → intake brief: decision, transferable principle, falsifier.
2. Claim-to-source verification → anchor ledger with exact locators and uncertainty.
3. Depth and scope control → bounded source tracing and explicit stop rule.
4. Adversarial review → record counterevidence and alternative explanations.
5. Local implementation grounding → map to existing code, evidence and owner before proposing.
6. Actionable conversion → a testable probe with target, baseline, cost and falsification threshold.

## Hardware & Local Codebase Grounding
At epyc-root `204d5bb`, `scripts/coordination/churn/filing.py:6` describes atomic single-winner filing and publication ordering; `scripts/coordination/churn/auto_file.py:9` respects live owners; `scripts/coordination/churn/scratch_guard.py:4` protects live overlapping scratch. These are concrete RTG-34 / PM-REAPER comparison points; source juries do not establish safe automated expulsion for shared repositories. REV-02 should review adversarial evidence and false sanctions with human-set rules.
MI210 gfx90a wave64, 64 KB LDS and 64 GB HBM2e: these are orchestration/evaluation proposals, not GPU kernels; measure GPU occupancy, latency and resource cost during the same agent workload before claiming benefit. Zen 5 EPYC 9655 AVX-512, NPS4: measure CPU execution and bandwidth contention with matched workloads; do not infer GPU or CPU speedups from these papers.
Skill hygiene: EVL-14 / UFH-01 should require paired no-skill, original, rewrite and optimizer arms, held-out item/content checks and cost; model-strength dependence matters. RTG-09: RM-3 quality/cost Pareto promotion should compare each model pool against the training-selected best model and share-preserving shuffle. RC-6a estimands require explicit denominators, paired uncertainty and abstentions; do not alter human-controlled measurement policy from this dive.

## Derived Actionables Ledger
| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-D12-1 | intake-3718 | INF-50 | Operator-requested research-intake refinements: six candidate mappings documented in dive; exact original six not supplied. | MI210 + Zen 5 |
| A-D12-2 | intake-3719 | INF-50 | Add boundary and bigger-picture framing to a bounded intake pilot. | MI210 + Zen 5 |
| A-D12-3 | intake-3720 | RTG-34 | Replay synthetic conflicting writes and malicious evidence against owner/filing/reaper guards; report false sanctions and preserve human authority. | MI210 + Zen 5 |
| A-D12-4 | intake-3721 | EVL-14 | Compare no skill, original, simple rewrite and agentic optimizer with held-out tests and costs; retain closed admission pending paired evidence. | MI210 + Zen 5 |
| A-D12-5 | intake-3722 | RTG-09 | Evaluate per-pool Pareto outcomes, best-model and share-preserving shuffle controls with held-out paired estimands. | MI210 + Zen 5 |
| A-D12-6 | intake-3733 | REV-02 | Compare live explanation against post-hoc review on matched traces and total review cost. | MI210 + Zen 5 |

## Dive-Surfaced Sources
| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| https://arxiv.org/abs/2604.22750 | intake-3722 | Agentic coding token cost composition relevant to local cost accounting. | ingest-and-dive |

## Re-encounters
- intake-3349: Freehand 2612.02442: requested re-encounter; distinguish lower-tier model caveat before transferring to local Qwen4 frontdoor.
- intake-2652: HarnessMM 2610.32813: requested re-encounter; revisit harness evidence and evaluation, no new version verified here.
- intake-2563: Octopus-SI-OS: requested re-encounter; borrow durable goal/permission/run/trigger records, per-project permissions, live widget feed and deny-by-default tool sandbox; do not fork.
- intake-1113: Anthropic multi-agent research system: requested re-encounter via /research/ URL alias; no new version indicated.

Artifact audit: clean
