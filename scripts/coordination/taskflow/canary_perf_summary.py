#!/usr/bin/env python3
"""Summarize completed taskflow units without writing into the source rows.

Quartiles use linear interpolation at (n-1)*p. Comparisons are descriptive,
unpaired differences of group medians (or pass rates), not causal estimates.

Denominator and evaluation hygiene (EV-CENSOR-DENOM-MAJK-1):
- Timeouts, refusals, and parse failures are counted in the decided denominator
  and never silently dropped.
- Both task-weighted (equal weight per distinct task) and session-pooled (equal
  weight per decided session) pass rates are emitted.
- Multi-rollout runs emit paired Maj@K vs Pass@K via ``compute_maj_vs_pass_at_k``.
- Stratified runs emit ``difficulty_strata_monotonicity`` to flag non-monotonic
  or flattened difficulty curves.
"""
import argparse
from collections import Counter, defaultdict
import itertools
import json
import math
from pathlib import Path
import random
import re
import statistics
import sys
import time

METRICS = {
    'decode_tok_s': ('perf', 'decode_tok_s_median'),
    'prefill_tok_s': ('perf', 'prefill_tok_s_median'),
    'ttft_s': ('perf', 'ttft_s_median'),
    'draft_acceptance': ('perf', 'draft_acceptance'),
    'draft_acceptance_per_request': ('perf', 'draft_acceptance_per_request_median'),
    'prefix_hit': ('perf', 'prefix_hit'),
    'aggregate_decode_tok_s': ('perf', 'aggregate_decode_tok_s'),
    'decode_only_aggregate_tok_s': ('perf', 'decode_only_aggregate_tok_s'),
    'output_tokens': ('tokens', 'output'),
    'wall_s': (None, 'wall_s'),
    'worker_wall_s': (None, 'worker_wall_s'),
}
COUNTS = ('degenerate_aborts', 'server_error_retries', 'bad_tool_args_seen', 'requests')


def source_path(row):
    row = Path(row).resolve()
    if (row / 'results.jsonl').is_file():
        return row / 'results.jsonl'
    return row / 'out' / 'results.jsonl'


def read_units(path):
    # A writer may be midway through the last line. Only newline-terminated
    # records are committed; malformed complete lines are errors, not omissions.
    data = path.read_bytes()
    lines = data.split(b'\n')[:-1]
    units = []
    for number, line in enumerate(lines, 1):
        if line.strip():
            try:
                value = json.loads(line)
                if not isinstance(value, dict):
                    raise ValueError('expected an object')
                units.append(value)
            except (ValueError, UnicodeDecodeError) as exc:
                raise ValueError(f'{path}:{number}: {exc}') from exc
    return units, bool(data and not data.endswith(b'\n'))


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def distribution(values):
    values = sorted(v for v in values if number(v))
    if not values:
        return {'n': 0, 'median': None, 'q1': None, 'q3': None, 'iqr': None}
    def quantile(p):
        pos = (len(values) - 1) * p
        lo, hi = math.floor(pos), math.ceil(pos)
        return values[lo] + (values[hi] - values[lo]) * (pos - lo)
    q1, q3 = quantile(.25), quantile(.75)
    return {'n': len(values), 'median': statistics.median(values),
            'q1': q1, 'q3': q3, 'iqr': q3 - q1}


PASS_VERDICTS = frozenset({'verified', 'accepted'})
TIMEOUT_TOKENS = frozenset({'timeout', 'timed_out', 'timed-out', 'wall_timeout', 'wall-timeout'})
REFUSAL_TOKENS = frozenset({'refused', 'refusal', 'worker-refused', 'worker_refused', 'safety_refusal', 'safety-refusal'})
PARSE_FAIL_TOKENS = frozenset({
    'parse_fail', 'parse-fail', 'parse_failed', 'parse-failed',
    'unparseable', 'invalid_parse', 'invalid-parse', 'format_error', 'format-error',
})
SAVED_ARTIFACT_PASS_TOKENS = frozenset({'verified', 'accepted', 'pass', 'passed', 'ok'})
SAVED_ARTIFACT_FAIL_TOKENS = frozenset({'rejected', 'fail', 'failed', 'error', 'timeout'})
DIFFICULTY_ORDER = {
    'very_easy': 0.0, 'trivial': 0.0,
    'easy': 1.0,
    'medium': 2.0, 'moderate': 2.0,
    'hard': 3.0, 'difficult': 3.0,
    'very_hard': 4.0, 'expert': 4.0, 'extreme': 4.0,
}
_DIFF_LEVEL_RE = re.compile(r'^(?:l|d|s|level|tier|stratum)[_\-\s]?(\d+(?:\.\d+)?)$', re.I)


def _norm_token(value):
    return str(value).strip().lower() if value is not None else ''


def is_passed(unit):
    if not isinstance(unit, dict):
        return bool(unit)
    if is_refusal(unit) or is_parse_fail(unit):
        return False
    verdict = _norm_token(unit.get('verdict'))
    if verdict in PASS_VERDICTS:
        return True
    if not verdict and isinstance(unit.get('passed'), bool):
        return unit['passed']
    return False


def is_timed_out(unit):
    if not isinstance(unit, dict):
        return False
    if unit.get('timed_out') is True or unit.get('censored') is True:
        return True
    return (
        _norm_token(unit.get('verdict')) in TIMEOUT_TOKENS
        or _norm_token(unit.get('failure_class')) in TIMEOUT_TOKENS
        or _norm_token(unit.get('reason')) in TIMEOUT_TOKENS
    )


def is_refusal(unit):
    if not isinstance(unit, dict):
        return False
    if unit.get('refused') is True or unit.get('is_refusal') is True:
        return True
    return (
        _norm_token(unit.get('verdict')) in REFUSAL_TOKENS
        or _norm_token(unit.get('failure_class')) in REFUSAL_TOKENS
        or _norm_token(unit.get('reason')) in REFUSAL_TOKENS
    )


def is_parse_fail(unit):
    if not isinstance(unit, dict):
        return False
    if (
        unit.get('parse_fail') is True
        or unit.get('parse_failed') is True
        or unit.get('invalid_parse') is True
    ):
        return True
    return (
        _norm_token(unit.get('verdict')) in PARSE_FAIL_TOKENS
        or _norm_token(unit.get('failure_class')) in PARSE_FAIL_TOKENS
        or _norm_token(unit.get('reason')) in PARSE_FAIL_TOKENS
    )


def saved_artifact_outcome(unit):
    """Return True/False when saved-artifact verification was recorded, else None."""
    if not isinstance(unit, dict):
        return None
    if isinstance(unit.get('saved_artifact_passed'), bool):
        return unit['saved_artifact_passed']
    verdict = _norm_token(unit.get('saved_artifact_verdict'))
    if verdict in SAVED_ARTIFACT_PASS_TOKENS:
        return True
    if verdict in SAVED_ARTIFACT_FAIL_TOKENS:
        return False
    nested = unit.get('saved_artifact')
    if isinstance(nested, dict):
        if isinstance(nested.get('passed'), bool):
            return nested['passed']
        nv = _norm_token(nested.get('verdict'))
        if nv in SAVED_ARTIFACT_PASS_TOKENS:
            return True
        if nv in SAVED_ARTIFACT_FAIL_TOKENS:
            return False
    return None


def is_decided(unit):
    """Count passes, rejections, timeouts, refusals, and parse failures in denominator."""
    if not isinstance(unit, dict):
        return True
    verdict = _norm_token(unit.get('verdict'))
    return (
        is_passed(unit)
        or verdict == 'rejected'
        or is_timed_out(unit)
        or is_refusal(unit)
        or is_parse_fail(unit)
    )


def task_key(unit, fallback_index=None):
    """Stable task identity for task-weighted pass rates and multi-rollout grouping."""
    if isinstance(unit, dict):
        for field in ('task_id', 'task', 'problem_id', 'item_id', 'key', 'unit_id'):
            val = unit.get(field)
            if val is not None and str(val).strip() != '':
                return str(val)
    return f'__unit_{fallback_index}' if fallback_index is not None else '__unit'


def _normalize_rollout(item):
    if isinstance(item, bool):
        return {'passed': item, 'answer': None, 'valid_answer': False}
    if not isinstance(item, dict):
        raise ValueError(f'rollout entry must be a dict or bool, got {type(item).__name__}')
    refused = is_refusal(item)
    parse_failed = is_parse_fail(item)
    if isinstance(item.get('passed'), bool):
        passed = item['passed']
    elif isinstance(item.get('correct'), bool):
        passed = item['correct']
    else:
        passed = is_passed(item)
    if refused or parse_failed:
        passed = False

    raw_answer = None
    for key in ('answer', 'extracted_answer', 'prediction'):
        if key in item and item[key] is not None:
            raw_answer = item[key]
            break
    if refused or parse_failed or raw_answer is None:
        answer, valid_answer = None, False
    else:
        text = str(raw_answer).strip()
        answer, valid_answer = (text, True) if text else (None, False)
    return {'passed': bool(passed), 'answer': answer, 'valid_answer': valid_answer}


def _answer_subset_maj_score(rollouts, indices):
    """Expected accuracy of plurality/majority voting over a k-rollout subset.

    Invalid/refusal/parse-fail rollouts stay in the denominator as unique
    non-winning tokens so they are never silently dropped and can never pool
    together to win a vote. Ties split expected credit uniformly across winners.
    """
    counts = Counter()
    answer_passed = {}
    for pos, idx in enumerate(indices):
        r = rollouts[idx]
        if r['valid_answer']:
            tok = ('valid', r['answer'])
            counts[tok] += 1
            answer_passed[tok] = answer_passed.get(tok, False) or r['passed']
        else:
            tok = ('invalid', pos)
            counts[tok] += 1
            answer_passed[tok] = False
    max_votes = max(counts.values())
    winners = [tok for tok, cnt in counts.items() if cnt == max_votes]
    return sum(1.0 for tok in winners if answer_passed[tok]) / len(winners)


def _binary_maj_at_k(n, c, k):
    """Exact hypergeometric P(passes in k-draw > k/2) from n rollouts with c passes."""
    min_j = (k // 2) + 1
    denom = math.comb(n, k)
    num = sum(
        math.comb(c, j) * math.comb(n - c, k - j)
        for j in range(min_j, min(k, c) + 1)
        if (k - j) <= (n - c)
    )
    return num / denom


def _unbiased_pass_at_k(n, c, k):
    """Unbiased Chen et al. (2021) Pass@K estimator via exact integer math.comb."""
    if n - c < k:
        return 1.0
    return 1.0 - (math.comb(n - c, k) / math.comb(n, k))


def compute_maj_vs_pass_at_k(records, k=None, *, n_mc=4000, seed=0):
    """Compute paired Maj@K and unbiased Pass@K across multi-rollout tasks.

    ``records`` may be either:
      - a mapping ``{task_id: [rollout, ...]}`` where each rollout is a dict or bool, or
      - a sequence of unit dicts (grouped by ``task_key``; a unit carrying a
        ``rollouts`` or ``samples`` list expands its rollouts under its task).

    Refusals, parse failures, and timeouts are always kept in ``n`` as non-passing
    rollouts (never dropped from the denominator). When discrete answers are
    present, ``Maj@K`` uses plurality voting over answers (exact over all
    ``comb(n, k)`` subsets when ``<= 10_000``, else deterministic seeded MC);
    otherwise it uses exact hypergeometric binary majority (``> k / 2`` passes).
    """
    if k is not None and (isinstance(k, bool) or not isinstance(k, int) or k < 1):
        raise ValueError(f'k must be a positive integer, got {k!r}')
    if isinstance(n_mc, bool) or not isinstance(n_mc, int) or n_mc < 1:
        raise ValueError(f'n_mc must be a positive integer, got {n_mc!r}')

    grouped = defaultdict(list)
    if isinstance(records, dict):
        for tid, rollouts in records.items():
            for item in rollouts:
                grouped[str(tid)].append(_normalize_rollout(item))
    else:
        for idx, unit in enumerate(records):
            if not isinstance(unit, dict):
                raise ValueError(f'expected dict unit at index {idx}')
            tid = task_key(unit, fallback_index=idx)
            nested = unit.get('rollouts') if isinstance(unit.get('rollouts'), list) else unit.get('samples')
            if isinstance(nested, list):
                for item in nested:
                    grouped[tid].append(_normalize_rollout(item))
            elif is_decided(unit):
                grouped[tid].append(_normalize_rollout(unit))

    total_tasks = len(grouped)
    if k is None:
        multi_counts = [len(rs) for rs in grouped.values() if len(rs) >= 2]
        if not multi_counts:
            return {
                'k': None,
                'maj_at_k': None,
                'pass_at_k': None,
                'pass_minus_maj': None,
                'sharpening_ratio': None,
                'eligible_tasks': 0,
                'skipped_tasks': total_tasks,
                'total_tasks': total_tasks,
                'mode': None,
                'per_task': {},
            }
        effective_k = min(multi_counts)
    else:
        effective_k = k

    rng = random.Random(seed)
    per_task = {}
    modes_seen = set()

    for tid in sorted(grouped):
        rollouts = grouped[tid]
        n = len(rollouts)
        if n < effective_k:
            continue
        c = sum(1 for r in rollouts if r['passed'])
        pass_k = _unbiased_pass_at_k(n, c, effective_k)

        has_answers = any(r['valid_answer'] for r in rollouts)
        if has_answers:
            task_mode = 'answer_majority'
            n_comb = math.comb(n, effective_k)
            if n == effective_k:
                maj_k = _answer_subset_maj_score(rollouts, tuple(range(n)))
            elif n_comb <= 10000:
                maj_k = sum(
                    _answer_subset_maj_score(rollouts, comb)
                    for comb in itertools.combinations(range(n), effective_k)
                ) / n_comb
            else:
                maj_k = sum(
                    _answer_subset_maj_score(rollouts, rng.sample(range(n), effective_k))
                    for _ in range(n_mc)
                ) / n_mc
        else:
            task_mode = 'binary_majority'
            maj_k = _binary_maj_at_k(n, c, effective_k)

        modes_seen.add(task_mode)
        per_task[tid] = {
            'n': n,
            'passed': c,
            'maj_at_k': maj_k,
            'pass_at_k': pass_k,
            'pass_minus_maj': pass_k - maj_k,
            'mode': task_mode,
        }

    eligible = len(per_task)
    skipped = total_tasks - eligible
    if eligible == 0:
        return {
            'k': effective_k,
            'maj_at_k': None,
            'pass_at_k': None,
            'pass_minus_maj': None,
            'sharpening_ratio': None,
            'eligible_tasks': 0,
            'skipped_tasks': skipped,
            'total_tasks': total_tasks,
            'mode': None,
            'per_task': {},
        }

    avg_maj = statistics.fmean(v['maj_at_k'] for v in per_task.values())
    avg_pass = statistics.fmean(v['pass_at_k'] for v in per_task.values())
    mode_label = next(iter(modes_seen)) if len(modes_seen) == 1 else 'mixed'
    return {
        'k': effective_k,
        'maj_at_k': avg_maj,
        'pass_at_k': avg_pass,
        'pass_minus_maj': avg_pass - avg_maj,
        'sharpening_ratio': (avg_maj / avg_pass) if avg_pass > 0.0 else None,
        'eligible_tasks': eligible,
        'skipped_tasks': skipped,
        'total_tasks': total_tasks,
        'mode': mode_label,
        'per_task': per_task,
    }


def _extract_difficulty(unit):
    if not isinstance(unit, dict):
        return None
    for key in ('difficulty_stratum', 'difficulty', 'difficulty_level', 'item_difficulty', 'stratum'):
        val = unit.get(key)
        if val is not None and str(val).strip() != '':
            return val
    for container in ('meta', 'task_meta'):
        sub = unit.get(container)
        if isinstance(sub, dict):
            for key in ('difficulty_stratum', 'difficulty', 'difficulty_level', 'item_difficulty', 'stratum'):
                val = sub.get(key)
                if val is not None and str(val).strip() != '':
                    return val
    return None


def _difficulty_sort_key(label):
    if isinstance(label, (int, float)) and not isinstance(label, bool) and math.isfinite(label):
        return (0, float(label), str(label))
    text = str(label).strip()
    try:
        val = float(text)
        if math.isfinite(val):
            return (0, val, text)
    except ValueError:
        pass
    norm = re.sub(r'[\s\-]+', '_', text.lower())
    if norm in DIFFICULTY_ORDER:
        return (1, DIFFICULTY_ORDER[norm], text)
    m = _DIFF_LEVEL_RE.fullmatch(text)
    if m:
        return (0, float(m.group(1)), text)
    return (2, 0.0, text)


def _average_ranks(values):
    indexed = sorted(enumerate(values), key=lambda item: item[1])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(indexed):
        j = i + 1
        while j < len(indexed) and indexed[j][1] == indexed[i][1]:
            j += 1
        avg_rank = (i + j - 1) / 2.0 + 1.0
        for pos in range(i, j):
            ranks[indexed[pos][0]] = avg_rank
        i = j
    return ranks


def _spearman_rank_corr(xs, ys):
    if len(xs) < 2 or len(xs) != len(ys):
        return None
    rx = _average_ranks(xs)
    ry = _average_ranks(ys)
    mx = statistics.fmean(rx)
    my = statistics.fmean(ry)
    dx = [a - mx for a in rx]
    dy = [b - my for b in ry]
    den_x = math.fsum(a * a for a in dx)
    den_y = math.fsum(b * b for b in dy)
    if den_x == 0.0 or den_y == 0.0:
        return 0.0
    return math.fsum(a * b for a, b in zip(dx, dy)) / math.sqrt(den_x * den_y)


def difficulty_strata_monotonicity(
    records,
    *,
    flat_range_threshold=0.05,
    inversion_tolerance=0.02,
):
    """Check whether pass rate decreases monotonically with item difficulty.

    Detects two sandbagging/calibration anomalies (van der Weij et al., intake-3088):
      1. ``non_monotonic``: a harder stratum exceeds an easier adjacent stratum by
         more than ``inversion_tolerance``.
      2. ``flattened``: mid-band pass-rate range across strata is ``<= flat_range_threshold``
         without hitting ceiling (``min >= 0.95``) or floor (``max <= 0.05``) saturation.
    """
    strata_rows = []
    if isinstance(records, dict):
        for label in sorted(records.keys(), key=_difficulty_sort_key):
            val = records[label]
            if isinstance(val, dict):
                passed = int(val.get('passed') or 0)
                decided = int(val.get('decided') or val.get('n') or 0)
                n_total = int(val.get('n') or decided)
                rate = val.get('pass_rate')
                if rate is None:
                    rate = (passed / decided) if decided > 0 else None
            elif number(val):
                passed, decided, n_total = None, None, None
                rate = float(val)
            else:
                raise ValueError(f'invalid stratum entry for {label!r}: {val!r}')
            strata_rows.append({
                'stratum': str(label),
                'n': n_total,
                'decided': decided,
                'passed': passed,
                'pass_rate': rate,
            })
    else:
        buckets = defaultdict(list)
        for u in records:
            diff = _extract_difficulty(u)
            if diff is not None:
                buckets[str(diff).strip()].append(u)
        for label in sorted(buckets.keys(), key=_difficulty_sort_key):
            members = buckets[label]
            decided_u = [u for u in members if is_decided(u)]
            passed_cnt = sum(1 for u in decided_u if is_passed(u))
            decided_cnt = len(decided_u)
            strata_rows.append({
                'stratum': str(label),
                'n': len(members),
                'decided': decided_cnt,
                'passed': passed_cnt,
                'pass_rate': (passed_cnt / decided_cnt) if decided_cnt else None,
            })

    populated = [row for row in strata_rows if number(row['pass_rate'])]
    if len(populated) < 2:
        return {
            'available': False,
            'n_strata': len(populated),
            'strata': strata_rows,
            'monotonic_non_increasing': None,
            'flattened': None,
            'saturation': None,
            'pass_rate_range': None,
            'easy_minus_hard': None,
            'spearman_rho': None,
            'inversions': [],
            'flag': None,
        }

    rates = [float(row['pass_rate']) for row in populated]
    inversions = []
    for prev, curr in zip(populated, populated[1:]):
        delta = float(curr['pass_rate']) - float(prev['pass_rate'])
        if delta > inversion_tolerance:
            inversions.append({
                'from_stratum': prev['stratum'],
                'to_stratum': curr['stratum'],
                'from_rate': prev['pass_rate'],
                'to_rate': curr['pass_rate'],
                'delta': delta,
            })

    monotonic = len(inversions) == 0
    rate_range = max(rates) - min(rates)
    easy_minus_hard = rates[0] - rates[-1]
    rho = _spearman_rank_corr(list(range(len(rates))), rates)

    if min(rates) >= 0.95:
        saturation = 'ceiling'
    elif max(rates) <= 0.05:
        saturation = 'floor'
    else:
        saturation = None

    flattened = (rate_range <= flat_range_threshold) and (saturation is None)

    if not monotonic and flattened:
        flag = 'non_monotonic_and_flattened'
    elif not monotonic:
        flag = 'non_monotonic'
    elif flattened:
        flag = 'flattened'
    elif saturation == 'ceiling':
        flag = 'ceiling_saturated'
    elif saturation == 'floor':
        flag = 'floor_saturated'
    else:
        flag = 'ok'

    return {
        'available': True,
        'n_strata': len(populated),
        'strata': strata_rows,
        'monotonic_non_increasing': monotonic,
        'flattened': flattened,
        'saturation': saturation,
        'pass_rate_range': rate_range,
        'easy_minus_hard': easy_minus_hard,
        'spearman_rho': rho,
        'inversions': inversions,
        'flag': flag,
    }


def summarize(units):
    verdicts = Counter(str(u.get('verdict') or 'unknown') for u in units)
    passed = sum(1 for u in units if is_passed(u))
    rejected = verdicts['rejected']
    timed_out_units = [u for u in units if is_timed_out(u)]
    timeout_count = len(timed_out_units)
    refusal_count = sum(1 for u in units if is_refusal(u))
    parse_fail_count = sum(1 for u in units if is_parse_fail(u))

    # Right-censored timeouts, refusals, and parse failures are always included
    # in the decided denominator and never silently dropped; only genuinely
    # unknown/undecided verdicts remain outside `decided`.
    decided_pairs = [(idx, u) for idx, u in enumerate(units) if is_decided(u)]
    decided = len(decided_pairs)
    session_pooled_pass_rate = passed / decided if decided else None

    # Dual weighting: equal weight per distinct task vs equal weight per session.
    by_task = defaultdict(list)
    for idx, u in decided_pairs:
        by_task[task_key(u, fallback_index=idx)].append(u)
    task_rates = [
        sum(1 for u in members if is_passed(u)) / len(members)
        for members in by_task.values()
    ]
    task_weighted_pass_rate = statistics.fmean(task_rates) if task_rates else None
    weighting_gap = (
        task_weighted_pass_rate - session_pooled_pass_rate
        if task_weighted_pass_rate is not None and session_pooled_pass_rate is not None
        else None
    )

    # Finished-only pass rate and saved-artifact evaluation on right-censored runs.
    finished_decided = [u for _, u in decided_pairs if not is_timed_out(u)]
    finished_only_pass_rate = (
        sum(1 for u in finished_decided if is_passed(u)) / len(finished_decided)
        if finished_decided
        else None
    )

    if timeout_count > 0:
        sa_outcomes = [saved_artifact_outcome(u) for u in timed_out_units]
        sa_checked = sum(1 for x in sa_outcomes if x is not None)
        sa_passed = sum(1 for x in sa_outcomes if x is True)
        # Fail-closed denominator over all timed-out units once artifact checks exist.
        saved_artifact_pass_rate = (sa_passed / timeout_count) if sa_checked > 0 else None
    else:
        sa_outcomes = [saved_artifact_outcome(u) for u in units]
        sa_checked = sum(1 for x in sa_outcomes if x is not None)
        sa_passed = sum(1 for x in sa_outcomes if x is True)
        saved_artifact_pass_rate = (sa_passed / sa_checked) if sa_checked > 0 else None

    failures = Counter(str(u.get('failure_class') or 'unknown') for u in units if u.get('verdict') == 'rejected')
    metrics = {}
    for name, (section, key) in METRICS.items():
        metrics[name] = distribution((u.get(section) or {}).get(key) if section else u.get(key) for u in units)
    totals = {}
    for key in COUNTS:
        vals = [(u.get('perf') or {}).get(key) for u in units]
        vals = [v for v in vals if number(v)]
        totals[key] = {'total': sum(vals), 'n': len(vals)}

    maj_vs_pass = compute_maj_vs_pass_at_k(units)
    strata_check = difficulty_strata_monotonicity(units)

    return {
        'n': len(units),
        'verdicts': dict(sorted(verdicts.items())),
        'passed': passed,
        'rejected': rejected,
        'decided': decided,
        'pass_rate': session_pooled_pass_rate,
        'session_pooled_pass_rate': session_pooled_pass_rate,
        'task_weighted_pass_rate': task_weighted_pass_rate,
        'task_count': len(by_task),
        'weighting_gap': weighting_gap,
        'finished_only_pass_rate': finished_only_pass_rate,
        'timeout_count': timeout_count,
        'timeout_rate': (timeout_count / len(units)) if units else None,
        'saved_artifact_checked_count': sa_checked,
        'saved_artifact_passed_count': sa_passed,
        'saved_artifact_pass_rate': saved_artifact_pass_rate,
        'refusal_count': refusal_count,
        'refusal_rate': (refusal_count / decided) if decided else None,
        'parse_fail_count': parse_fail_count,
        'parse_fail_rate': (parse_fail_count / decided) if decided else None,
        'maj_vs_pass_at_k': maj_vs_pass,
        'difficulty_strata_monotonicity': strata_check,
        'rejected_by_failure_class': dict(sorted(failures.items())),
        'metrics': metrics,
        'totals': totals,
    }


def device_for(path):
    matches = set(re.findall(r'(?i)(?:^|[^a-z0-9])(cpu|gpu)(?=$|[^a-z0-9])', str(path)))
    matches = {x.upper() for x in matches}
    return next(iter(matches)) if len(matches) == 1 else 'unknown'


def family(arm):
    match = re.match(r'^([RF])(?:-|$)', arm, re.I)
    return match.group(1).upper() if match else None


def compare(kind, a, b):
    # b minus a; counts for every metric expose missing-value denominators.
    changes = {}
    for name in METRICS:
        x, y = a['summary']['metrics'][name], b['summary']['metrics'][name]
        changes[name] = {'delta': y['median'] - x['median'] if x['median'] is not None and y['median'] is not None else None,
                         'n_a': x['n'], 'n_b': y['n']}
    x, y = a['summary']['pass_rate'], b['summary']['pass_rate']
    tw_a, tw_b = a['summary'].get('task_weighted_pass_rate'), b['summary'].get('task_weighted_pass_rate')
    sp_a, sp_b = a['summary'].get('session_pooled_pass_rate'), b['summary'].get('session_pooled_pass_rate')
    to_a, to_b = a['summary'].get('timeout_rate'), b['summary'].get('timeout_rate')
    return {
        'kind': kind, 'a': a['id'], 'b': b['id'],
        'n_a': a['summary']['n'], 'n_b': b['summary']['n'],
        'pass_rate_delta': y - x if x is not None and y is not None else None,
        'pass_rate_n_a': a['summary']['decided'], 'pass_rate_n_b': b['summary']['decided'],
        'task_weighted_pass_rate_delta': tw_b - tw_a if tw_a is not None and tw_b is not None else None,
        'session_pooled_pass_rate_delta': sp_b - sp_a if sp_a is not None and sp_b is not None else None,
        'timeout_rate_delta': to_b - to_a if to_a is not None and to_b is not None else None,
        'metrics': changes,
    }


def build(rows, overrides):
    groups, sources = [], []
    for row in rows:
        path = source_path(row)
        units, pending = read_units(path)
        device = overrides.get(str(Path(row).resolve()), device_for(row))
        sources.append({'row': str(Path(row).resolve()), 'results': str(path), 'device': device, 'pending_partial_line': pending, 'n': len(units)})
        buckets = defaultdict(list)
        for unit in units:
            buckets[(str(unit.get('arm') or 'unknown'), str(unit.get('model') or 'unknown'),
                     str(unit.get('np') if unit.get('np') is not None else 'unknown'),
                     unit.get('thinking') if isinstance(unit.get('thinking'), bool) else None)].append(unit)
        for (arm, model, np, thinking), members in sorted(buckets.items(), key=lambda item: str(item[0])):
            groups.append({'id': f'{Path(row).resolve()} | {arm} | model={model} np={np} thinking={thinking}',
                           'row': str(Path(row).resolve()), 'device': device, 'arm': arm, 'family': family(arm),
                           'model': model, 'np': np, 'thinking': thinking, 'summary': summarize(members)})
    comparisons = []
    for i, a in enumerate(groups):
        for b in groups[i + 1:]:
            if (a['model'], a['np']) != (b['model'], b['np']):
                continue
            if a['row'] != b['row'] and {a['device'], b['device']} == {'CPU', 'GPU'} and a['arm'] == b['arm'] and a['thinking'] == b['thinking']:
                cpu, gpu = (a, b) if a['device'] == 'CPU' else (b, a)
                comparisons.append(compare('GPU - CPU', cpu, gpu))
            if a['row'] == b['row'] and {a['family'], b['family']} == {'R', 'F'} and a['thinking'] == b['thinking']:
                r, f = (a, b) if a['family'] == 'R' else (b, a)
                comparisons.append(compare('F - R', r, f))
            if a['row'] == b['row'] and a['family'] and a['family'] == b['family'] and {a['thinking'], b['thinking']} == {True, False}:
                no, yes = (a, b) if a['thinking'] is False else (b, a)
                comparisons.append(compare('think - nothink', no, yes))
    return {'sources': sources, 'groups': groups, 'comparisons': comparisons}


def fmt(value):
    return 'NA' if value is None else f'{value:.3f}'


def markdown(report):
    lines = ['# Performance summary', '', 'Completed newline-terminated units only. Quartiles use linear interpolation; comparisons are unpaired differences of medians, not causal estimates. Timeouts, refusals, and parse failures are included in the decided denominator; only unknown verdicts are excluded.', '']
    for source in report['sources']:
        lines.append(f"Source: `{source['results']}`; device={source['device']}; n={source['n']}; partial line pending={source['pending_partial_line']}")
    for group in report['groups']:
        s = group['summary']
        lines += [
            '', f"## {group['id']}", '',
            f"Device: {group['device']}; units: {s['n']}; pass: {s['passed']}/{s['decided']} ({fmt(s['pass_rate'])}); task-weighted: {fmt(s.get('task_weighted_pass_rate'))} (tasks={s.get('task_count', 0)}); session-pooled: {fmt(s.get('session_pooled_pass_rate'))}; rejected: {s['rejected']}; verdicts: {s['verdicts']}; rejected by failure class: {s['rejected_by_failure_class']}",
            f"Right-censoring & denominator: timeout_rate={fmt(s.get('timeout_rate'))} ({s.get('timeout_count', 0)}/{s['n']}); saved_artifact_pass_rate={fmt(s.get('saved_artifact_pass_rate'))}; refusal_count={s.get('refusal_count', 0)}; parse_fail_count={s.get('parse_fail_count', 0)}; finished_only_pass_rate={fmt(s.get('finished_only_pass_rate'))}",
        ]
        mvp = s.get('maj_vs_pass_at_k') or {}
        if mvp.get('eligible_tasks'):
            lines.append(
                f"Multi-rollout (k={mvp['k']}, eligible_tasks={mvp['eligible_tasks']}): Maj@K={fmt(mvp.get('maj_at_k'))}; Pass@K={fmt(mvp.get('pass_at_k'))}; Pass@K-Maj@K={fmt(mvp.get('pass_minus_maj'))}"
            )
        dsm = s.get('difficulty_strata_monotonicity') or {}
        if dsm.get('available'):
            lines.append(
                f"Difficulty strata (n={dsm['n_strata']}): flag={dsm.get('flag')}; monotonic={dsm.get('monotonic_non_increasing')}; flattened={dsm.get('flattened')}; spearman_rho={fmt(dsm.get('spearman_rho'))}"
            )
        lines += ['', '| Metric | n | Median | Q1 | Q3 | IQR |', '| --- | ---: | ---: | ---: | ---: | ---: |']
        for name, v in s['metrics'].items():
            lines.append(f"| {name} | {v['n']} | {fmt(v['median'])} | {fmt(v['q1'])} | {fmt(v['q3'])} | {fmt(v['iqr'])} |")
        lines += ['', 'Totals (with available-unit counts): ' + ', '.join(f"{k}={v['total']} (n={v['n']})" for k, v in s['totals'].items())]
    lines += ['', '## Comparisons', '']
    if not report['comparisons']:
        lines.append('No comparable groups available.')
    for c in report['comparisons']:
        lines += [f"### {c['kind']}", '', f"A: {c['a']} (n={c['n_a']})  ", f"B: {c['b']} (n={c['n_b']})", '', f"Pass rate difference: {fmt(c['pass_rate_delta'])} (decided n={c['pass_rate_n_a']}, {c['pass_rate_n_b']}); task-weighted Δ={fmt(c.get('task_weighted_pass_rate_delta'))}; timeout_rate Δ={fmt(c.get('timeout_rate_delta'))}", '', '| Metric | B − A | n A | n B |', '| --- | ---: | ---: | ---: |']
        for name, v in c['metrics'].items():
            lines.append(f"| {name} | {fmt(v['delta'])} | {v['n_a']} | {v['n_b']} |")
        lines.append('')
    return '\n'.join(lines) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rows', nargs='+', help='row directories, or their output directories')
    parser.add_argument('--output-dir', default='.', help='destination outside all input rows (default: current directory)')
    parser.add_argument('--device', action='append', default=[], metavar='ROW=CPU|GPU', help='override path-based device detection')
    parser.add_argument('--watch', type=float, metavar='SECONDS', help='poll for input changes at this interval')
    args = parser.parse_args(argv)
    if args.watch is not None and (not math.isfinite(args.watch) or args.watch <= 0):
        parser.error('--watch must be positive and finite')
    overrides = {}
    for spec in args.device:
        row, sep, device = spec.rpartition('=')
        if not sep or device.upper() not in ('CPU', 'GPU') or str(Path(row).resolve()) not in {str(Path(r).resolve()) for r in args.rows}:
            parser.error('--device must be ROW=CPU or ROW=GPU for an input row')
        overrides[str(Path(row).resolve())] = device.upper()
    out = Path(args.output_dir).resolve()
    paths = [source_path(row) for row in args.rows]
    for row, path in zip(args.rows, paths):
        # Protect both an explicitly supplied output directory and its parent row.
        root = Path(row).resolve()
        if root == path.parent and (root.name == 'out' or root.name.startswith('out.')):
            root = root.parent
        if out == root or root in out.parents:
            parser.error('output directory must be outside input rows')
    out.mkdir(parents=True, exist_ok=True)
    previous = None
    try:
        while True:
            signature = [(p.stat().st_size, p.stat().st_mtime_ns) for p in paths]
            if signature != previous:
                report = build(args.rows, overrides)
                text = markdown(report)
                for name, content in [('canary-perf-summary.json', json.dumps(report, indent=2, allow_nan=False) + '\n'), ('canary-perf-summary.md', text)]:
                    target = out / name
                    temp = target.with_suffix(target.suffix + '.tmp')
                    temp.write_text(content, encoding='utf-8')
                    temp.replace(target)
                print(text, flush=True)
                previous = signature
            if args.watch is None:
                break
            time.sleep(args.watch)
    except (OSError, ValueError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
