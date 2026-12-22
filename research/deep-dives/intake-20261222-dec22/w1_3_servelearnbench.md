<!-- ENTRY: intake-4454 -->
# intake-4454 — ServeLearnBench: How Well Can Agents Self-Improve from Serving Experience? (arXiv:2610.07792v1)

Authors are Haizhong Zheng, Yizhuo Di, Ranajoy Sadhukhan, Shuowei Jin and Beidi Chen (Carnegie Mellon University and Amazon; Infini-AI-Lab). This dive read the whole extracted HTML of v1 (five receipted chunks, 102,322 characters), from the abstract through Appendix D.6. Every table (Tables 1-12) and every figure caption (Figures 1-13) was reviewed against the surrounding text. The disposition is adopt_patterns with high relevance. Novelty is medium and credibility is 4 of 5: the appendix is careful and states its limits, but each table cell is a single run with no confidence interval.

## What the paper builds

The paper defines an evolving-environment streaming dataset (EESD). It is a chronological stream of environment windows. Each window has a latent policy state that stays fixed inside the window and can change at a window boundary, so a rule can be introduced, revised, withdrawn or brought back. Each window holds serving tasks, which return outcome feedback, followed by test tasks, which return none. Both splits cover the same active behavioural components with disjoint instances, so a test score measures transfer to new instances rather than memorisation. A second, orthogonal axis labels each task Hidden-Dependent (the visible information cannot decide the correct behaviour) or Fully Specified (it can). The Fully Specified slice measures collateral damage: whether learning breaks behaviour that was already correct.

There are three domains. Retail is a tau-bench-style multi-turn support environment with categorical hidden eligibility rules. Banking is a case-review environment with numeric thresholds and scoped restrictions. Pitch is single-turn sales copy scored against a latent customer-preference profile. Each domain has three tiers: L1 is acquisition, L2 is revision and composition, and L3 is non-monotonic change with reversals, removals and re-entry. That gives nine scenarios, 53 windows, 4,508 serving tasks and 3,210 test tasks. Two reference arms bound the learnable headroom. Blind uses only the visible information. Oracle also receives the active hidden policy.

Retail and Banking use a deterministic verifier. It hashes the canonicalised terminal database (SHA-256) and multiplies a state indicator by an answer indicator, so neither a correct answer nor a correct state can compensate for the other. Pitch uses a fixed GLM-5.3 Flash judge that returns only an M/C/N checklist per attribute plus a list of unsupported claims; deterministic code turns this into a multiplicative rubric score.

## Main results, re-derived from Table 2

I recomputed the headline averages from the 28 published rows. Oracle's Hidden average over six models is 95.42 and Blind's is 14.13, which matches the stated 95.4 and 14.1. Over the four open-weight models, Prime averages 61.7 and CH 57.65; RAG, Mem0 and SkillOpt average 43.35, 38.33 and 39.8, which matches the quoted 38.3-43.4 band.

The Retail L3 maximum is 59.6, from GLM-5.3 with Continual Harness. The paper's stated median of 22.0 is only the lower of the two middle values: with 28 cells, the conventional median of 22.0 and 22.4 is 22.2. This is a cosmetic discrepancy, and I recorded it as PARTIAL rather than overturned.

Two omitted pairs explain the "28 of 30": Prime was skipped for Opus 5 and GPT-5.6 Terra on cost grounds. That omission matters for how the results read. The best Hidden average of any pair in the table is Opus 5 with CH at 73.4 (cost 2,449), not a Prime lane. The NeoCognition SWM post (intake-4438) compares itself against exactly this Opus 5 setting.

Prime collapses on Pitch L2 and L3 for Kimi K3 (16.9 and 29.9), while CH is strong there. Rankings are therefore domain-dependent, and a single average hides this.

The "4-101x" cost claim also checks out once computed as each learning lane's cost divided by the same model's Oracle cost. The minimum is 4.1 (GPT-5.6 Terra with SkillOpt) and the maximum is 100.7 (GLM-5.3 with Prime at 2,930 against 29.1). One detail is easy to miss in the table: Blind lanes cost 1.1-1.6x their Oracle lanes on every model. Disclosing the policy shortens trajectories as well as raising reward. The same effect is plausible for our own conventions documents.

## Cost and where learning spend goes

Table 3 and Figure 13 split cost into serving and learning. On the held-out tests, Prime costs 0.1423 per task at a Hidden score of 61.7. CH costs 0.0736 per task (52% of Prime) at 57.7.

By API cost, learning takes 56-62% of SkillOpt's spend and 48-76% of Mem0's. For CH the share is 14-31% and for Prime 30-40%. By tokens, CH's learning share drops to 5-8%, because its serving turns resend prompt, store and skill overviews that are mostly served from prefix cache. This cache-friendly pattern is exactly what our CFI-2 decision (a stable library prefix plus k=5) bought for the episodic path.

RAG is the only harness whose test task costs more than its serving task. Its retrieved exemplars keep lengthening the prompt, which is the "expansive memory" failure that the SWM post also describes.

## Learning dynamics (Section 5, Appendix D)

The analysis attributes each serving ticket to the rule that decides it, using counterfactual re-decisions with the ground-truth engines. It then defines three metrics:

- **AULC_10** is the mean correctness over the first ten encounters with a new policy.
- **Exploration AUC_E** is the mean count of distinct answers minus one over the first eight tickets.
- **Knowledge-acquisition AUC_KA** is the mean correctness over the five tickets after the first success.

Prime and CH learn fastest. Their AULC_10 is 54.9 and 49.9 in Banking and 37.7 and 36.2 in Retail; SkillOpt scores 18.2 and 11.1.

The exploration AUC ordering is Prime 1.16, CH 1.02, RAG 0.88, Mem0 0.65 and SkillOpt 0.51. This exactly matches the Hidden-reward ordering (Spearman 1.00 over five points), and the order holds for every horizon K from 4 to 12. At the 30-cell harness-domain-tier level the correlation falls to 0.75. A within-model variant at 0.90/0.75 shows that stronger models exploring more is not the explanation.

Knowledge acquisition is a separate bottleneck from exploration. SkillOpt reuses a success at 68% but rarely finds one. RAG often finds the right answer but reuses it at only 38%. Mem0's 41% rests on just 6 Retail policies.

Appendix D.2 adds a result that bears on our supersession work. On the first ticket after a rule returns to the manual, most harnesses still act on the superseded policy, even though a harness that had learned nothing would answer correctly. Mem0, an append-only store, drops a learned policy more slowly than it learned it (43% against 70% on the fourth to sixth ticket), and RAG behaves similarly. Prime and CH drop as fast as they learn.

## Caveats the dive surfaced

- **Not compute-matched.** The harnesses are compared as complete systems under different budgets. Prime runs its own sandboxed code runtime, which is stronger than the shared one-call-per-turn ReAct loop, so a CH-versus-Prime gap mixes runtime with learning layer.
- **SkillOpt gets extra help.** Its adapter receives window segmentation through its update schedule and replays served tasks (about 0.85 extra executions per served ticket). That is privileged relative to a live deployment.
- **Reasoning visibility differs by provider.** Terra returns no chain of thought and Opus returns only a summary, so trajectory-learning harnesses see different evidence on the closed models.
- **Single runs.** Each cell summarises one run.
- **Weighting moves the averages.** Equal-setting weighting lifts Retail-heavy averages: item-weighted, Mem0 drops from 38.3 to 30.7.
- **Blind is a noisy floor.** Appendix D.6 shows Blind is an imperfect zero-learning baseline. Opus 5 Blind scores 69.1/52.7/58.8 on Banking Fully Specified cases because it speculates about undocumented restrictions after a prompt warning. Fully Specified deltas against Blind are therefore not pure learning damage.
- **Training-based learning (Appendix D.5).** SFT and GRPO from serving traces stalled at 14B and 32B because successful trajectories were too rare to give a group-relative signal.

## Grounding against our stack

**SWM (intake-4438).** NeoCognition reports beating the best continual-learning method in this paper with the same models and effort. This dive confirms that the comparison point is the Opus 5 block, where Prime was never run. That claim should therefore be read as SWM against CH at 73.4 Hidden, not against Prime. The SWM's compressive consolidation and explicit supersession target exactly the failure modes ServeLearnBench measures: RAG prompt growth, and slow dropping in append-only Mem0 and RAG.

**SkillBank and memory-program.md.** Today SkillBank stores prose skill types (SKILL_TYPES at orchestrator 02127f1) with deprecate(), and the episodic store is an append-only EpisodicStore. The D.2 learn-versus-drop curves give a direct test for MEM-RETRO-SUPERSEDE-FLAG-1: after a convention changes, measure correctness on the first tickets that the superseded skill would answer wrongly.

**T4-v1.1.** T4-v1.1 is a sealed static pool of 178 tasks (118 dev, 60 holdout). It has no windows, no Hidden/Fully Specified labels and no Blind/Oracle arms, so on its own it cannot separate learning gains from collateral damage. The EESD protocol supplies the missing design for the SWM-LITE-T4-AB-1 and T4-SMART-NOVICE-ARMS-1 lines:

- Order the tasks into windows by repository convention epoch.
- Freeze the memory state before test probes, and keep test trajectories out of every write.
- Add a Blind arm (memory off) and an Oracle arm (conventions document injected).
- Label tasks Hidden when the needed convention is absent from the visible prompt, and report the Fully Specified delta beside the Hidden gain.

**DeepSeek V4.1 Flash.** The paper evaluates DeepSeek V4.1 Flash, the model family we serve on :8074. Its published row gives a ready external reference for a local SkillBank or SWM-lite run on Banking L1: Blind 0.0, Oracle 100.0, CH 83.3 and Prime 71.4 Hidden.

## Actions and expansion

I filed three ledger rows:

1. **Protocol upgrade.** Upgrade the T4 memory A/B protocol with EESD windows, Blind/Oracle arms and Hidden/Fully Specified slices.
2. **Offline analyzers.** Port AULC_10, AUC_E, AUC_KA and the learn-versus-drop curves as offline analyzers over SkillBank and episodic trajectories.
3. **Local pilot.** Run ServeLearnBench Banking L1 locally on DeepSeek V4.1 Flash with Blind, Oracle and SkillBank arms.

The paper's own GitHub repository (Infini-AI-Lab/ServeLearnBench) is marked expand for wave 2. It holds the environments, verifiers and window schedules that the pilot needs, and it appears neither in this run's manifest (intake-4432 to 4455) nor in intake_index.yaml.

Training-based adaptation is declined for this lane, on the paper's own Appendix D.5 evidence: sparse outcome rewards gave the group-relative update no contrast. The deterministic hashed-state verifier is kept on watch until a stateful tool domain enters our evaluations.
