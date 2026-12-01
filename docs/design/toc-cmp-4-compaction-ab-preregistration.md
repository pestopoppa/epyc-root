# TOC-CMP-4 Pre-Registration Protocol: Three-Arm Compaction A/B (`raw_tail`, `summary`, `fifo`)

**Status:** Pre-registered before live confirmatory execution (`TOC-CMP-4`, `handoffs/active/context-and-token-economy.md`).  
**Scope:** Offline statistical design, arm contracts, power justification, co-primary reliability metrics, and fail-closed evaluator specification (`repos/epyc-inference-research/scripts/eval/toc_cmp4_compaction_ab.py`, schema `toc_cmp4.ab_report.v1`).  
**Governing framework:** `MEASUREMENT.md` (paired orchestrator A/B conventions, `P-AB-1`, `BOUNDED-NULL-1`, `FLOOR-UNIT-1`).  
**Relationship to prior drafts:** Supersedes the earlier deferred-arms option-(a) sketch in `docs/design/toc-cmp-4-preregistration-20261109.md` by explicitly registering the three-arm contrast family `(raw_tail, summary, fifo)` requested by `TOC-CMP-4`, implementing exact unbiased `Pass^3` reporting alongside `Pass^1` accuracy and non-termination surfaces, and backing the protocol with an executable power verifier and fail-closed evaluator in `epyc-inference-research`. Any future `TOC-SUPERSEDE-1` M2 supersession/step-reduce arm must remain a separate exploratory extension and must not mutate this frozen 3-arm confirmatory matrix.

---

## 1. Primary Question, Endpoint, and Minimum Detectable Effect (MDE)

**Question:** At matched, pre-frozen compaction boundaries on long-horizon agent trajectories, does replacing folded conversation history under compaction arm $A$ vs arm $B \in \{\text{raw\_tail}, \text{summary}, \text{fifo}\}$ change the post-boundary rate of blocked or error actions per step?

### 1.1 Primary Endpoint: `blocked_actions_per_step` (BAPS)

- **Direction:** **Lower is better** (`lower_is_better`).
- **Definition:** For each completed run reaching its forced compaction boundary turn $b$, examine the first $W = 5$ ordered post-boundary actions (turns $b+1$ through $b+5$, or $1 \le n_{\text{actions}} \le 5$ if the episode terminates cleanly after at least 1 post-boundary action):
  $$\text{BAPS} = \frac{\sum_{j=1}^{n_{\text{actions}}} \mathbb{I}\!\left[(\text{blocked}_j \lor \text{error}_j) \land \neg \text{deliberate\_reread}_j\right]}{n_{\text{actions}}}.$$
- **Deliberate log re-reads:** Deliberate `peek()` / spilled-log re-reads stay in the window denominator $n_{\text{actions}}$ (up to $W=5$) and are **excluded** from the blocked numerator so lawful retrieval is never penalized as a blocked action.
- **Zero-denominator and pre-boundary voids:** A trajectory that terminates before reaching boundary $b$, or terminates on boundary $b$ with $n_{\text{actions}} = 0$, has **undefined** BAPS (`UNKNOWN`, never scored as `0.0`). Whole-point voiding and same-stratum reserve replacement follow §7a of `toc-cmp-4-preregistration-20261109.md`, and voided points do not count toward the `>= 30` valid paired points requirement.

### 1.2 Minimum Detectable Effect and Multiplicity Control

- **Pre-registered MDE:** $\Delta_{\text{MDE}} = 0.10$ blocked actions per step ($|\Delta \text{BAPS}| \ge 0.10$).
- **Family-wise error rate:** Two-sided $\alpha = 0.05$, controlled across the $m = 3$ pairwise arm contrasts (`raw_tail - summary`, `raw_tail - fifo`, `summary - fifo`) via **Holm–Bonferroni** step-down adjustment of two-sided empirical bootstrap $p$-values.
- **Simultaneous intervals:** Each contrast reports:
  1. Marginal 95% **BCa** (bias-corrected and accelerated) bootstrap CI,
  2. Marginal 95% **percentile** bootstrap CI, and
  3. Conservative **Bonferroni family-wise** simultaneous $(1 - \alpha / 3) \approx 98.333\%$ CI.
- **Target statistical power:** $1 - \beta \ge 0.80$ ($80\%$) per model.

---

## 2. Three Pre-Registered Arms & Pairing Contract

All three arms execute on identical pinned models, builds, server recipes, sampling parameters, and frozen compaction points. Models are **always evaluated separately**; cross-model pooling is prohibited for primary hypothesis tests.

| Arm ID | Mechanism | Budget & Context Contract |
|---|---|---|
| `raw_tail` | Verbatim raw suffix retention | Keeps the newest raw conversation turns / tool outputs verbatim up to the post-compaction token budget; drops older middle history without LLM rewriting. |
| `summary` | Structured compaction summary | Replaces eligible middle-zone turns with a structured compaction summary / execution brief while preserving pinned system/task instructions and protected recent turns. |
| `fifo` | First-In, First-Out sliding eviction | Evicts the oldest non-pinned turns / tool outputs strictly in arrival order until within the token budget, without summarization or selective salience retention. |

### 2.1 Paired Experimental Structure

- **Unit of analysis:** One paired **compaction point** $i = (\text{task\_id}, \text{boundary\_turn}_i)$ frozen prior to execution with its stratum label $s_i \in \{\text{early}, \text{middle}, \text{late}\}$.
- **Minimum sample size:** $N \ge 30$ valid paired compaction points **per model**, stratified across boundary terciles (`early`, `middle`, `late`; target $\ge 10$ points per stratum for balanced confirmation).
- **Repeats per `(point, arm)`:** $R \in [8, 12]$ paired repeats (nominal $R = 8$; extensible up to $R = 12$ only via pre-registered schedule, never outcome-peeking).
- **Shared seed schedule:** Repeat index $r \in \{0, \dots, R-1\}$ at point $i$ uses the exact same sampling seed across all three arms `(raw_tail, summary, fifo)`, inducing exact `(point, repeat)` pairing. Arm execution order per point is randomized by a deterministic seeded permutation recorded in the run manifest.
- **Run volume per model:** $N \times R \times 3 \in [720, 1080]$ runs per model for $N = 30$ and $R \in [8, 12]$.

---

## 3. Analytic and Monte-Carlo Power Justification (`N >= 30`, `R in [8, 12]`)

Let $d_{i,r} = \text{BAPS}_{i,a,r} - \text{BAPS}_{i,b,r}$ be the paired difference at compaction point $i$ and shared-seed repeat $r$, modeled hierarchically as:
$$d_{i,r} = \Delta + u_i + e_{i,r}, \qquad u_i \sim \mathcal{N}(0, \sigma_{\text{between}}^2), \quad e_{i,r} \sim \mathcal{N}(0, \sigma_{\text{within}}^2),$$
where $\sigma_{\text{between}}$ captures task/boundary heterogeneity across compaction points and $\sigma_{\text{within}}$ captures within-point stochastic decode noise across paired repeats.

Averaging over $R$ repeats at point $i$, the per-point paired difference $\bar{d}_i = \frac{1}{R} \sum_{r=0}^{R-1} d_{i,r}$ has variance:
$$\sigma_{\bar{d}}^2 = \sigma_{\text{between}}^2 + \frac{\sigma_{\text{within}}^2}{R}, \qquad \text{SE}(\bar{d}) = \frac{\sigma_{\bar{d}}}{\sqrt{N}}.$$

### 3.1 Analytic Ceiling

For $N = 30$ paired points, two-sided $\alpha = 0.05$ ($z_{0.975} = 1.9600$, $t_{29,0.975} = 2.0452$), and $80\%$ power ($z_{0.80} = 0.8416$):
$$\sigma_{\bar{d}} \le \frac{\text{MDE} \cdot \sqrt{N}}{z_{1-\alpha/2} + z_{1-\beta}} = \frac{0.10 \cdot \sqrt{30}}{1.9600 + 0.8416} \approx 0.1955.$$
Under the conservative Holm–Bonferroni step-1 threshold $\alpha / 3 = 0.01667$ ($z_{1-\alpha/6} = 2.3940$), $80\%$ power holds whenever $\sigma_{\bar{d}} \le 0.1693$.

### 3.2 Grounded BAPS Dispersion and Power at `R = 8..12`

Because BAPS is an average over $W = 5$ post-boundary actions, single-arm within-point SD satisfies $\sigma_{\text{arm, within}} \le \sqrt{0.25 / 5} \approx 0.2236$ (and is typically smaller under positive shared-seed pairing). With realistic benchmark dispersion $\sigma_{\text{within}} = 0.25$ and $\sigma_{\text{between}} = 0.12$:

| Design $(N, R)$ | $\sigma_{\bar{d}}$ | Analytic Power ($\alpha = 0.05$) | Analytic Power (Holm step-1, $\alpha/3$) |
|---|---|---|---|
| $N = 30, R = 8$ | `0.1490` | `0.9442` (`>= 0.80`) | `0.8636` (`>= 0.80`) |
| $N = 30, R = 10$ | `0.1437` | `0.9575` (`>= 0.80`) | `0.8899` (`>= 0.80`) |
| $N = 30, R = 12$ | `0.1400` | `0.9655` (`>= 0.80`) | `0.9067` (`>= 0.80`) |

All designs with $N \ge 30$ and $R \in [8, 12]$ achieve $> 86\%$ power even under the strictest step-1 multiplicity penalty, and are verified deterministically via `verify_mde_power()` using both exact non-central $t$ (`scipy.stats.nct`) and seeded Monte-Carlo simulation (`n_sim >= 1000`). If an empirical run exhibits observed $\hat{\sigma}_{\bar{d}}$ above the pre-registered MDE ceiling, the evaluator explicitly flags `underpowered_for_mde` rather than claiming null equivalence (`BOUNDED-NULL-1`).

---

## 4. Boundary-Stratified Cluster Bootstrap Specification

- **Resampling unit:** Intact paired compaction points (preserving all 3 arms and their full repeat cluster $r \in \{0, \dots, R-1\}$ at every resampled point).
- **Justification:** Resampling paired point clusters within boundary strata:
  1. Preserves exact within-point arm pairing and shared-seed repeat pairing across all three arms simultaneously;
  2. Exactly matches the hierarchical cluster variance $\sigma_{\text{between}}^2 + \sigma_{\text{within}}^2 / R$ without double-counting within-point repeat variance; and
  3. Preserves exact unbiasedness of the nonlinear U-statistic `Pass^3` estimator (whereas with-replacement Stage-2 resampling of repeats within clusters biases $\binom{s^*}{3}/\binom{R}{3}$ toward $(s/R)^3$).
- **Strata preservation:** For each boundary stratum $s \in \{\text{early}, \text{middle}, \text{late}\}$ containing $N_s$ paired points, each replicate $b \in \{1, \dots, B\}$ draws $N_s$ points uniformly with replacement from stratum $s$.
- **Replicates & determinism:** $B \ge 10{,}000$ replicates (`n_boot = 10_000` default) driven by an explicit deterministic integer `seed` via `numpy.random.default_rng(seed)`.
- **Two-sided empirical $p$-value:**
  $$p_{\text{raw}} = \min\!\left(1.0,\; \frac{2 \cdot \left(1 + \min\!\left(\#\{\hat{\Delta}_b^* \le 0\},\; \#\{\hat{\Delta}_b^* \ge 0\}\right)\right)}{B + 1}\right).$$
- **Intervals:** Both 95% percentile CI and 95% stratified-jackknife BCa CI are reported for every contrast and arm summary, alongside Bonferroni family-wise $(1 - \alpha/3)$ CIs for the three primary BAPS contrasts.

---

## 5. Co-Primary Reliability & Quality Metrics (`Pass^3`, `Pass^1`, Non-Termination)

An arm that lowers blocked tool actions by truncating reasoning or abandoning hard goals would appear favorable on BAPS alone. Therefore, every evaluation reports the following metrics **alongside** BAPS with boundary-stratified bootstrap intervals:

1. **`Pass^3` (3-repeat consistency reliability, higher is better):**
   For a compaction point $i$ and arm $a$ with $s_{i,a}$ verified task successes out of $R_i \ge 3$ repeats, the exact unbiased hypergeometric/combinatoric probability that 3 independent draws all succeed is:
   $$\widehat{\text{Pass}^3}_{i,a} = \frac{\binom{s_{i,a}}{3}}{\binom{R_i}{3}} = \frac{s_{i,a}(s_{i,a}-1)(s_{i,a}-2)}{R_i(R_i-1)(R_i-2)},$$
   averaged across all $N$ paired points per arm (and per boundary stratum).
   - **Calibration visibility:** The evaluator also reports the biased plug-in $\hat{p}^3 = (s_{i,a} / R_i)^3$ and $\widehat{\text{Pass}^3} - \hat{p}^3$ so finite-$R$ bias (e.g., at $s=3, R=8$: unbiased $1/56 \approx 0.01786$ vs biased $(3/8)^3 \approx 0.05273$) is never conflated.
2. **`Pass^1` (Task accuracy, higher is better):**
   Mean per-point solve rate $\frac{1}{N} \sum_{i=1}^N \frac{s_{i,a}}{R_i}$.
3. **Non-termination rate (`non_termination_rate`, lower is better):**
   Explicit fraction of repeats terminating due to budget exhaustion, turn cap, or `NA` / non-terminal exit (`non_terminal == True`). Any row with `non_terminal == True` is forbidden from scoring `correct == True`.

---

## 6. Fail-Closed Validation & Decision Rule

### 6.1 Fail-Closed Schema Rules

`validate_experiment_design(rows)` **refuses analysis** (`CompactionABValidationError` / `ValueError`) if any of the following holds:
- Fewer than `30` valid paired compaction points for any model in the dataset (after excluding explicitly marked `void_point=True` points);
- Any `(model_id, point_id, arm)` has repeat count $R \notin [8, 12]$;
- Any non-voided point is missing any of the three required arms (`raw_tail`, `summary`, `fifo`);
- Any point has an invalid stratum ($\notin \{\text{early}, \text{middle}, \text{late}\}$), inconsistent stratum or `boundary_turn` across arms/repeats (unpaired boundary), mismatched repeat IDs across arms, mismatched shared repeat `seed` across arms (when `seed` is present), or duplicate `(model_id, point_id, arm, repeat)` entries;
- Any non-voided row has `valid=False`, non-finite or out-of-range `baps` ($\notin [0, 1]$), non-boolean `correct` or `non_terminal`, or `non_terminal=True` paired with `correct=True`.

### 6.2 Decision Rule per Model

1. **Floor-effect check:** If all three arms have $\overline{\text{BAPS}} = 0.0$, report `floor_effect` (endpoint uninformative; do not claim arm equivalence).
2. **MDE clearance per contrast $(a, b)$:** A contrast clears the pre-registered decision gate (`mde_cleared = True`, verdict `effect_detected`) if and only if:
   - $p_{\text{Holm}} \le 0.05$,
   - the 95% BCa CI excludes `0.0`, **and**
   - $|\hat{\Delta}_{\text{BAPS}}| \ge 0.10$.
3. **Sub-MDE significance:** If $p_{\text{Holm}} \le 0.05$ and the CI excludes `0.0` but $|\hat{\Delta}_{\text{BAPS}}| < 0.10$, label `statistically_significant_below_mde` (never promoted as clearing the MDE).
4. **Bounded null (`BOUNDED-NULL-1`):** If no contrast clears significance, check empirical $\hat{\sigma}_{\bar{d}}$ against the 80%-power MDE SD ceiling; label `underpowered_no_effect` if exceeded, else `no_effect_established`.
5. **Co-primary guardrail:** Report `Pass^3`, `Pass^1`, and `non_termination_rate` deltas alongside every BAPS contrast verdict.
