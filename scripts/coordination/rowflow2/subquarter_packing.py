"""Deterministic, declare-only sub-quarter placement and queue accounting."""
from dataclasses import dataclass

from cost_placement import (
    CostModel,
    DeclareOnlyViolation,
    PlacementDecision,
    _pick_cost,
    score_placement,
    validate_declare_only_row,
)


def _normalize(row):
    """Turn an explicit width and optional CPU pool into a rowflow Need."""
    import rowflow2 as rf

    need = validate_declare_only_row(row)
    widths = [row[k] for k in ('cpu_count', 'subquarter_width') if k in row]
    if not widths and 'allowed_quarters' in row and need.width is not None:
        widths = [need.width]
    if not widths:
        if 'allowed_quarters' in row:
            raise DeclareOnlyViolation('allowed_quarters requires a floating width')
        return dict(row)
    if any(isinstance(w, bool) or not isinstance(w, int) or not 1 <= w < 24 for w in widths):
        raise DeclareOnlyViolation('subquarter width must be an integer in 1..23')
    if len(set(widths)) != 1:
        raise DeclareOnlyViolation('conflicting subquarter widths')
    width = widths[0]
    if row['threads'] > width + (8 if row['gpu'] != 'none' else 0):
        raise DeclareOnlyViolation('threads exceed declared width')
    pool = set(need.allowed())
    quarters = row.get('allowed_quarters', range(4))
    if not isinstance(quarters, (list, tuple, set, frozenset, range)) or not quarters:
        raise DeclareOnlyViolation('invalid allowed_quarters')
    parsed = set()
    for q in quarters:
        if isinstance(q, str) and q in ('q0', 'q1', 'q2', 'q3', 'Q0', 'Q1', 'Q2', 'Q3'):
            q = int(q[1])
        if isinstance(q, bool) or not isinstance(q, int) or q not in range(4):
            raise DeclareOnlyViolation('invalid allowed_quarters')
        parsed.add(q)
    pool &= set().union(*(rf.QUARTERS[q] for q in parsed))
    if len(pool) < width:
        raise DeclareOnlyViolation('declared pool smaller than width')
    result = dict(row, cpus=f"any-{width}-of-" + ','.join(str(c) for c in sorted(pool)))
    validate_declare_only_row(result)
    return result


def _pick_packed(need, usable, model):
    import rowflow2 as rf

    if need.min_width() >= 24:
        return _pick_cost(need, usable)
    candidates = []
    for q in range(4):
        free = set(usable) & set(rf.QUARTERS[q])
        if need.options is not None:
            options = [o for o in need.options if o <= free and len(o) < 24]
        else:
            available = sorted((need.pool & free) - need.fixed)
            if not need.fixed <= free or len(available) < need.width:
                continue
            options = [frozenset(available[:need.width]) | need.fixed]
        for cores in options:
            if cores:
                # Tightest free quarter first, then lowest deterministic CPU slice.
                residual = len(free) - len(cores)
                candidates.append((model.w_fragmentation * residual, residual, tuple(sorted(cores)), cores))
    return min(candidates, default=(None, None, None, None))[3]


@dataclass(frozen=True)
class QuarterPackingReceipt:
    before_admitted_count: int
    after_admitted_count: int
    quarters_used_before: int
    quarters_used_after: int
    idle_cores_in_used_quarters_before: int
    idle_cores_in_used_quarters_after: int
    queued_subquarter_rows_before: int
    queued_subquarter_rows_after: int
    assignments_before: dict
    assignments_after: dict


def queue_status_comparison(before_admitted, after_admitted, pending_rows):
    """Compare two actual admission results; pending_rows is the original queue.

    Inputs are grant iterables (or Plans). Idle cores use packable quarter capacity,
    excluding the permanently reserved smoke lane.
    """
    import rowflow2 as rf

    before = list(getattr(before_admitted, 'grants', before_admitted))
    after = list(getattr(after_admitted, 'grants', after_admitted))
    rows = list(pending_rows)
    sub = {r['id'] for r in rows if 0 < rf.grant_need(_normalize(r)).min_width() < 24}

    def stats(grants):
        used = set().union(*(set(g.cores) for g in grants)) if grants else set()
        quarters = {c // 24 for c in used}
        capacity = sum(len(rf.QUARTERS[q]) for q in quarters)
        assignments = {g.id: tuple(f'c{c}' for c in sorted(g.cores)) for g in grants}
        return len(quarters), capacity - len(used & rf.ROW_CORES), len(sub - {g.id for g in grants}), assignments

    b, a = stats(before), stats(after)
    return QuarterPackingReceipt(len(before), len(after), b[0], a[0], b[1], a[1], b[2], a[2], b[3], a[3])


def admit_subquarter_packed(pending, grants, now, **kwargs):
    """Admit with BFD inside priority/aging bands, retaining rowflow safety gates."""
    import rowflow2 as rf

    model = kwargs.pop('model', None) or CostModel()
    rows = [_normalize(row) for row in pending]

    def age(row):
        published = rf.parse_iso(row.get('published_at'))
        return row.get('wait_age_s', max(0, now - published) if published is not None else 0)

    def order(row):
        need = rf.grant_need(row)
        width = need.min_width() if need else 0
        return (model.w_priority * row['priority_rank'] - model.w_age * age(row),
                -width, row.get('published_at') or '', row['id'])

    plan = rf._admit_greedy(rows, grants, now, _placement_order=sorted(rows, key=order),
                            _placement_pick=lambda need, usable: _pick_packed(need, usable, model), **kwargs)
    admitted = {g.id: g for g in plan.grants}
    seen = set()
    for row in rows:
        if row['id'] in seen:
            continue
        seen.add(row['id'])
        grant = admitted.get(row['id'])
        cores = grant.cores if grant else frozenset()
        total, parts = score_placement(row, cores, model=model, ram_cap=kwargs.get('ram_cap', rf.RAM_BOOKABLE_GIB),
                                      disk_cap=kwargs.get('disk_free'), wait_age_s=age(row))
        tokens = tuple(f'c{c}' for c in sorted(cores)) + (('gpu',) if grant and grant.gpu != 'none' else ())
        plan.decisions.append(PlacementDecision(row['id'], bool(grant), total, parts, tokens,
                                                tuple(sorted({c // 24 for c in cores})),
                                                'admitted' if grant else plan.skipped.get(row['id'], 'not admitted')))
    return plan
