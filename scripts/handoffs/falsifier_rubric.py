#!/usr/bin/env python3
"""Advisory cheapest-falsifier pre-experiment ranking (intake-5129, Han Xiao steering rubric; stage1-unverified source).
Purely a screening/ranking helper for Stage-3 / AutoPilot proposals: cheaper falsifiers of a central claim run first.
It is NOT a promotion ladder and gates nothing."""
from dataclasses import dataclass

COST_TIERS = ('cpu-seconds', 'cpu-minutes', 'mi210-minutes', 'colab-cu')   # ascending cost
_FIELDS = ('cheapest_falsifier', 'claimed_contribution', 'paired_ablation_control', 'kill_criterion')


@dataclass
class FalsifierPlan:
    name: str
    cheapest_falsifier: str = ''          # concrete lowest-cost test that could disprove the claim
    falsification_cost_tier: str = ''     # one of COST_TIERS
    claimed_contribution: str = ''        # the marginal contribution being claimed
    paired_ablation_control: str = ''     # paired control/ablation isolating that contribution
    kill_criterion: str = ''              # observable result that abandons the claim


def validate(plan):
    """Advisory problems (empty = complete)."""
    p = [f'missing {f}' for f in _FIELDS if not str(getattr(plan, f) or '').strip()]
    if plan.falsification_cost_tier not in COST_TIERS:
        p.append(f'falsification_cost_tier must be one of {COST_TIERS}')
    return p


def score(plan):
    """Lower = run sooner. Cost tier dominates (x10); each missing/invalid field adds 1 (an incomplete plan can't cheaply falsify)."""
    tier = COST_TIERS.index(plan.falsification_cost_tier) if plan.falsification_cost_tier in COST_TIERS else len(COST_TIERS)
    return tier * 10 + len(validate(plan))


def rank(plans):
    """Plans ordered cheapest-falsifier first (stable on ties)."""
    return sorted(plans, key=score)
