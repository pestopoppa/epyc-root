"""Offline tests of the opt-in sub-quarter admission policy."""
import pytest  # noqa: I001
from rf2 import T0, rf, spec
from cost_placement import DeclareOnlyViolation
from subquarter_packing import queue_status_comparison


def pack(rows, grants=(), **kwargs):
    return rf.admit(rows, grants, T0, placement_policy='subquarter_packed', **kwargs)


def test_three_and_comparison():
    rows = [spec(str(i), cpus='24-47', threads=8, subquarter_width=8) for i in range(3)]
    after = pack(rows)
    assert [g.cores for g in after.grants] == [frozenset(range(i, i + 8)) for i in (24, 32, 40)]
    before = pack(rows[:1])
    receipt = queue_status_comparison(before, after, rows)
    assert (receipt.before_admitted_count, receipt.after_admitted_count) == (1, 3)
    assert (receipt.quarters_used_before, receipt.quarters_used_after) == (1, 1)
    assert (receipt.idle_cores_in_used_quarters_before, receipt.idle_cores_in_used_quarters_after) == (16, 0)
    assert (receipt.queued_subquarter_rows_before, receipt.queued_subquarter_rows_after) == (2, 0)
    assert rf.QUARTERS[2].isdisjoint(set().union(*(g.cores for g in after.grants)))
    assert rf.QUARTERS[3].isdisjoint(set().union(*(g.cores for g in after.grants)))
    assert len(pack([spec('large', cpus='48-95', threads=48)], after.grants).grants) == 1
    assert receipt.assignments_after['0'] == tuple(f'c{i}' for i in range(24, 32))


def test_mixed_widths_bfd_and_fixed():
    rows = [spec(str(n), cpus='24-47', threads=n, cpu_count=n) for n in (4, 12, 8)]
    plan = pack(rows)
    assert [len(g.cores) for g in plan.grants] == [12, 8, 4]
    assert len(set().union(*(g.cores for g in plan.grants))) == 24
    assert all(len({c // 24 for c in g.cores}) == 1 for g in plan.grants)
    fixed = pack([spec('fixed', cpus='24-31', threads=8), spec('next', cpus=8, threads=8)])
    assert fixed.grants[0].cores == frozenset(range(24, 32))
    assert fixed.grants[1].cores == frozenset(range(32, 40))
    assert not pack([spec('cross', cpus='18-25', threads=4)]).grants


def test_smoke_lane_and_allowed_quarters():
    rows = [spec(str(i), cpus=8, threads=8, cpu_count=8, allowed_quarters=['q0']) for i in range(3)]
    plan = pack(rows)
    assert len(plan.grants) == 2
    assert all(not g.cores & rf.SMOKE_CORES for g in plan.grants)
    assert all(max(g.cores) < 20 for g in plan.grants)


@pytest.mark.parametrize('kwargs,changes', [({'ram_cap': 10}, {'ram': 6}),
                                            ({'disk_free': 3}, {'disk': 2}),
                                            ({}, {'gpu': 'exclusive'})])
def test_resource_limits(kwargs, changes):
    rows = [spec(str(i), cpus=8, threads=8, **changes) for i in range(2)]
    plan = pack(rows, **kwargs)
    assert len(plan.grants) == 1
    assert len(plan.skipped) == 1


def test_validation_and_locality():
    bad = spec('bad', cpus=8, threads=8)
    del bad['ram_gib']
    with pytest.raises(DeclareOnlyViolation):
        pack([bad])
    with pytest.raises(DeclareOnlyViolation):
        pack([spec('bad-width', cpus=8, threads=8, cpu_count=24)])
    row = spec('impossible', cpus='any-8-of-0-3,24-27', threads=8)
    assert not pack([row]).grants


def test_aging_and_determinism():
    rows = [spec('a', cpus=8, threads=8, rank=30, wait_age_s=100000),
            spec('b', cpus=8, threads=8, rank=10)]
    first = pack(rows)
    assert first == pack(rows)
    assert first.grants[0].id == 'a'
    assert all(len(d.numa_nodes) == 1 for d in first.decisions)
