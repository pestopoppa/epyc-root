"""Declare-only, deterministic placement policy for rowflow2."""
import math
import re
from dataclasses import dataclass


class DeclareOnlyViolation(ValueError):
    """A resource declaration is absent or invalid."""


@dataclass(frozen=True)
class CostModel:
    w_gpu: float = 4.0
    w_cpu: float = 1.0
    w_ram: float = 1.0
    w_disk: float = 1.0
    w_numa: float = 1.0
    w_fragmentation: float = 0.1
    w_priority: float = 1.0
    w_age: float = 1 / 3600


@dataclass(frozen=True)
class PlacementDecision:
    row_id: str
    admitted: bool
    total_cost: float
    cost_breakdown: dict
    selected_tokens: tuple
    numa_nodes: tuple
    reason: str


def _rf():
    # Imported lazily to avoid a circular import when rowflow2 loads this module.
    import rowflow2
    return rowflow2


def validate_declare_only_row(row):
    """Validate the v4 resource declaration without inspecting launcher contents."""
    rf = _rf()
    if row.get('schema', rf.SCHEMA) != rf.SCHEMA:
        raise DeclareOnlyViolation('schema must be epyc.row.v4')
    for key in rf.SPEC_FIELDS:
        if key not in row:
            raise DeclareOnlyViolation(f'missing declared {key}')
    for key in ('ram_gib', 'disk_gib', 'estimate_s', 'min_window_s', 'priority_rank'):
        value = row[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise DeclareOnlyViolation(f'invalid declared {key}')
        if key != 'priority_rank' and (value < 0 or (key == 'estimate_s' and value == 0)):
            raise DeclareOnlyViolation(f'out-of-range declared {key}')
    for key in ('wait_age_s', 'duration_s', 'est_duration_s'):
        if key in row and (isinstance(row[key], bool) or not isinstance(row[key], (int, float))
                           or not math.isfinite(row[key]) or row[key] < 0
                           or (key != 'wait_age_s' and row[key] == 0)):
            raise DeclareOnlyViolation(f'invalid declared {key}')
    if row['gpu'] not in rf.GPU_MODES or not isinstance(row['quiet'], bool):
        raise DeclareOnlyViolation('invalid declared gpu or quiet')
    if isinstance(row['cpus'], str) and any(int(n) >= 96 for n in re.findall(r'\d+', row['cpus'])):
        raise DeclareOnlyViolation('cpu tokens must be in c0..c95')
    try:
        need = rf.parse_cpus(row['cpus'])
    except (ValueError, TypeError) as exc:
        raise DeclareOnlyViolation(f'invalid declared cpus: {exc}') from exc
    if not isinstance(row['threads'], int) or isinstance(row['threads'], bool) or row['threads'] < 1:
        raise DeclareOnlyViolation('invalid declared threads')
    if row['threads'] > need.min_width() + (8 if row['gpu'] != 'none' else 0):
        raise DeclareOnlyViolation('threads exceed declared resources')
    if need.min_width() == 0 and row['gpu'] == 'none':
        raise DeclareOnlyViolation('no declared compute resource')
    return need


def score_placement(row, cores, *, model=None, ram_cap=1069, disk_cap=None,
                    waiters=(), horizon_s=0, wait_age_s=None):
    """Return (total, components); lower cost is preferred."""
    model = model or CostModel()
    cores = frozenset(cores)
    nodes = {c // 24 for c in cores}
    duration = row.get('duration_s', row.get('est_duration_s', row['estimate_s']))
    age = row.get('wait_age_s', 0) if wait_age_s is None else wait_age_s
    blocking = 0.0
    for waiter in waiters:
        if waiter['priority_rank'] < row['priority_rank']:
            wn = _rf().grant_need(waiter)
            if (waiter['quiet'] or row['quiet'] or (wn and cores & wn.allowed())
                    or (row['gpu'] != 'none' and waiter['gpu'] != 'none')):
                blocking += max(0, duration - horizon_s) * max(1, row['priority_rank'] - waiter['priority_rank'])
    parts = {
        'gpu': model.w_gpu * (row['gpu'] != 'none' or row['quiet']),
        'cpu': model.w_cpu * len(cores) / 92,
        'ram': model.w_ram * row['ram_gib'] / max(ram_cap, 1),
        'disk': model.w_disk * row['disk_gib'] / max(disk_cap or 1, 1),
        'numa': model.w_numa * max(0, len(nodes) - 1),
        'fragmentation': model.w_fragmentation * sum(1 for n in nodes if 0 < sum(c // 24 == n for c in cores) < 24),
        'blocking': blocking,
        'priority': model.w_priority * row['priority_rank'],
        'aging': -model.w_age * age,
    }
    return sum(parts.values()), parts


def _pick_cost(need, usable):
    rf = _rf()
    usable = set(usable)
    if not need.fixed <= usable:
        return None
    if need.options is not None:
        options = [o for o in need.options if o <= usable]
    else:
        cand = sorted((need.pool & usable) - need.fixed)
        if len(cand) < need.width:
            return None
        # Enumerate node orderings, packing into already fragmented nodes first.
        import itertools
        options = []
        for order in itertools.permutations(range(4)):
            chosen = []
            for n in order:
                available = [c for c in cand if c // 24 == n]
                # Prefer a contiguous run when one is available.
                width = min(len(available), need.width - len(chosen))
                runs = [available[i:i + width] for i in range(len(available) - width + 1)] if width else [[]]
                run = min(runs, key=lambda x: ((x[-1] - x[0] + 1 - len(x)) if x else 0, x))
                chosen.extend(run)
                if len(chosen) == need.width:
                    break
            options.append(frozenset(chosen) | need.fixed)
    if not options:
        return None
    def key(cores):
        nodes = {c // 24 for c in cores}
        fragmented_clean = sum(1 for n in nodes if set(rf.QUARTERS[n]) <= usable and not rf.QUARTERS[n] <= cores)
        gaps = sum(max(c for c in cores if c // 24 == n) - min(c for c in cores if c // 24 == n) + 1
                   - sum(c // 24 == n for c in cores) for n in nodes)
        return (len(nodes), fragmented_clean, gaps, tuple(sorted(cores)))
    return min(options, key=key)


def select_cost_based_admissions(pending, grants, now, **kwargs):
    """Return the standard Plan with structured decision receipts in plan.decisions."""
    rf = _rf()
    model = kwargs.pop('model', None) or CostModel()
    for row in pending:
        validate_declare_only_row(row)
    def age(row):
        published = rf.parse_iso(row.get('published_at'))
        return row.get('wait_age_s', max(0, now - published) if published is not None else 0)
    busy = set().union(*(g.cores for g in grants)) if grants else set()
    free = rf.ROW_CORES - busy
    def evaluate(row, cores):
        total, parts = score_placement(row, cores, model=model, ram_cap=kwargs.get('ram_cap', rf.RAM_BOOKABLE_GIB),
                                       disk_cap=kwargs.get('disk_free'), wait_age_s=age(row))
        for waiter in pending:
            if waiter['priority_rank'] >= row['priority_rank'] or waiter['id'] == row['id']:
                continue
            probe = rf._admit_greedy([waiter], grants, now, **kwargs)
            if probe.hold is None:
                continue
            hold = probe.hold
            if not (set(cores) & hold.cores or (hold.gpu and (row['gpu'] != 'none' or row['quiet']))):
                continue
            duration = row.get('duration_s', row.get('est_duration_s', row['estimate_s']))
            parts['blocking'] += max(0, duration - max(0, hold.eta - now)) * max(
                1, row['priority_rank'] - waiter['priority_rank'])
        return total + parts['blocking'], parts
    def order(row):
        need = rf.grant_need(row)
        cores = _pick_cost(need, free) if need else frozenset()
        cost, _ = evaluate(row, cores or ())
        # Effective priority is unbounded in age; cost breaks equal-priority ties.
        return (model.w_priority * row['priority_rank'] - model.w_age * age(row),
                cost, row.get('published_at') or '', row['id'])
    plan = rf._admit_greedy(pending, grants, now, _placement_order=sorted(pending, key=order),
                            _placement_pick=_pick_cost, **kwargs)
    admitted = {g.id: g for g in plan.grants}
    seen = set()
    for row in pending:
        if row['id'] in seen:
            continue
        seen.add(row['id'])
        grant = admitted.get(row['id'])
        cores = grant.cores if grant else frozenset()
        total, breakdown = evaluate(row, cores)
        tokens = tuple(f'c{c}' for c in sorted(cores)) + (('gpu',) if grant and grant.gpu != 'none' else ())
        plan.decisions.append(PlacementDecision(row['id'], bool(grant), total, breakdown, tokens,
                                                tuple(sorted({c // 24 for c in cores})),
                                                'admitted' if grant else plan.skipped.get(row['id'], 'not admitted')))
    return plan


def admit_subquarter_packed(pending, grants, now, **kwargs):
    """Compose sub-quarter packing with the standard admission engine."""
    from subquarter_packing import admit_subquarter_packed as admit_packed
    return admit_packed(pending, grants, now, **kwargs)
