"""Offline checks for declare-only placement and its integration."""
import pytest  # noqa: I001
from rf2 import T0, rf, spec
from cost_placement import (
    CostModel,
    DeclareOnlyViolation,
    score_placement,
    validate_declare_only_row,
)


@pytest.mark.parametrize('key,value', [('cpus', None), ('gpu', None), ('ram_gib', None),
                                       ('disk_gib', None), ('estimate_s', None),
                                       ('cpus', 'c96'), ('cpus', 'from launcher'),
                                       ('ram_gib', -1), ('estimate_s', 0), ('gpu', 'auto')])
def test_invalid_declarations(key, value):
    row = spec('bad')
    if value is None:
        del row[key]
    else:
        row[key] = value
    row['launcher'] = '/bin/sh --threads 24 --gpu'
    with pytest.raises(DeclareOnlyViolation):
        validate_declare_only_row(row)


def test_locality_and_smoke_lane():
    row = spec('local', cpus=8, threads=8)
    grant = rf.admit([row], [], T0, placement_policy='cost_based').grants[0]
    assert len({c // 24 for c in grant.cores}) == 1
    assert max(grant.cores) - min(grant.cores) == 7
    assert not grant.cores & rf.SMOKE_CORES


def test_backfill_and_hold():
    active = rf.Grant('active', frozenset(range(48, 72)), 'exclusive', False, 0, 0, T0, T0 + 100, 100)
    high = spec('high', cpus='48-71', gpu='exclusive', rank=1, est=100, minwin=0)
    short = spec('short', cpus='48-51', rank=20, est=20, minwin=0)
    # Use free cores within the high row's alternative pool for the backfill.
    high['cpus'] = 'any-24-of-48-95'
    short['cpus'] = '72-75'
    plan = rf.admit([high, short], [active], T0, placement_policy='cost_based')
    assert [g.id for g in plan.grants] == ['short']
    long = dict(short, id='long', estimate_s=200)
    plan = rf.admit([high, long], [active], T0, placement_policy='cost_based')
    assert not plan.grants


def test_aging_and_explanation():
    low = spec('low', cpus=4, threads=4, rank=50)
    medium = spec('medium', cpus=4, threads=4, rank=20)
    costs = [score_placement(low, {0, 1, 2, 3}, wait_age_s=n)[0] for n in (0, 1000, 200000)]
    assert costs[0] > costs[1] > costs[2]
    assert costs[-1] < score_placement(medium, {0, 1, 2, 3})[0]
    low['wait_age_s'] = 200000
    plan = rf.admit([medium, low], [], T0, placement_policy='cost_based')
    assert plan.grants[0].id == 'low'
    assert plan.decisions[0].cost_breakdown and plan.decisions[0].selected_tokens
    assert CostModel().w_age > 0


def test_determinism_disjointness_and_holds():
    rows = [spec(str(i), cpus=8, threads=8, rank=i) for i in range(8)]
    a = rf.admit(rows, [], T0, placement_policy='cost_based')
    b = rf.admit(rows, [], T0, placement_policy='cost_based')
    assert a == b
    allcores = [c for g in a.grants for c in g.cores]
    assert len(allcores) == len(set(allcores))
    assert not set(allcores) & rf.SMOKE_CORES
    assert not rf.admit(rows, [], T0, hold='operator', placement_policy='cost_based').grants
