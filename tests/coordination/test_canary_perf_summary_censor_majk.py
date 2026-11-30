"""Tests for EV-CENSOR-DENOM-MAJK-1 extensions in canary_perf_summary.py."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / 'scripts/coordination/taskflow/canary_perf_summary.py'
spec = importlib.util.spec_from_file_location('canary_perf_summary_ext', SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def test_right_censoring_refusal_parse_fail_in_denominator():
    units = [
        # 2 passing sessions
        {'task_id': 't1', 'verdict': 'verified'},
        {'task_id': 't2', 'verdict': 'accepted'},
        # 1 plain rejection
        {'task_id': 't3', 'verdict': 'rejected', 'failure_class': 'tests-fail'},
        # 3 timed-out sessions: 2 had passing saved artifacts on disk, 1 failed
        {'task_id': 't4', 'verdict': 'rejected', 'timed_out': True, 'saved_artifact_passed': True},
        {'task_id': 't5', 'verdict': 'timeout', 'saved_artifact_verdict': 'verified'},
        {'task_id': 't6', 'verdict': 'rejected', 'timed_out': True, 'saved_artifact_passed': False},
        # 2 refusals: one standalone verdict='refused', one verdict='rejected' + worker-refused (no double-count)
        {'task_id': 't7', 'verdict': 'refused'},
        {'task_id': 't8', 'verdict': 'rejected', 'reason': 'worker-refused'},
        # 2 parse failures: one standalone parse_fail, one unparseable
        {'task_id': 't9', 'verdict': 'parse_fail'},
        {'task_id': 't10', 'verdict': 'unparseable'},
        # 1 genuinely unknown verdict (remains excluded from decided denominator)
        {'task_id': 't11', 'verdict': 'unknown'},
    ]

    s = mod.summarize(units)
    assert s['n'] == 11
    assert s['passed'] == 2
    # All 10 non-unknown units are in decided (refusals, parse_fails, and timeouts never dropped or double-counted!)
    assert s['decided'] == 10
    assert s['pass_rate'] == pytest.approx(2 / 10)
    assert s['session_pooled_pass_rate'] == pytest.approx(2 / 10)
    assert s['timeout_count'] == 3
    assert s['timeout_rate'] == pytest.approx(3 / 11)
    assert s['saved_artifact_checked_count'] == 3
    assert s['saved_artifact_passed_count'] == 2
    assert s['saved_artifact_pass_rate'] == pytest.approx(2 / 3)
    assert s['refusal_count'] == 2
    assert s['refusal_rate'] == pytest.approx(2 / 10)
    assert s['parse_fail_count'] == 2
    assert s['parse_fail_rate'] == pytest.approx(2 / 10)
    # Finished-only excludes the 3 timed-out sessions (2 passed / 7 finished decided)
    assert s['finished_only_pass_rate'] == pytest.approx(2 / 7)


def test_saved_artifact_pass_rate_fail_closed_and_unchecked_none():
    # When timeouts occur without any saved-artifact inspection, rate must be None (not 0.0)
    unchecked = [
        {'task_id': 't1', 'verdict': 'verified'},
        {'task_id': 't2', 'verdict': 'rejected', 'timed_out': True},
    ]
    s_none = mod.summarize(unchecked)
    assert s_none['timeout_count'] == 1
    assert s_none['saved_artifact_checked_count'] == 0
    assert s_none['saved_artifact_pass_rate'] is None

    # When saved artifacts are inspected on timed-out units, missing artifact counts in timeout denominator
    partial = [
        {'task_id': 't1', 'verdict': 'timeout', 'saved_artifact': {'passed': True}},
        {'task_id': 't2', 'verdict': 'timeout', 'saved_artifact': {'passed': False}},
        {'task_id': 't3', 'verdict': 'timeout'},  # no artifact saved -> fail-closed
    ]
    s_part = mod.summarize(partial)
    assert s_part['timeout_count'] == 3
    assert s_part['saved_artifact_passed_count'] == 1
    assert s_part['saved_artifact_pass_rate'] == pytest.approx(1 / 3)

    # Contradictory unit flagged refused=True can never count as passed
    contradictory = [{'task_id': 't1', 'verdict': 'verified', 'refused': True}]
    s_con = mod.summarize(contradictory)
    assert s_con['passed'] == 0
    assert s_con['refusal_count'] == 1
    assert s_con['decided'] == 1
    assert s_con['pass_rate'] == 0.0


def test_dual_task_weighted_vs_session_pooled_pass_rate():
    # Unbalanced session counts per task (intake-3055 bias):
    # task_easy has 3 passing sessions; task_hard has 1 failing session.
    units = [
        {'task_id': 'task_easy', 'verdict': 'verified'},
        {'task_id': 'task_easy', 'verdict': 'verified'},
        {'task_id': 'task_easy', 'verdict': 'accepted'},
        {'task_id': 'task_hard', 'verdict': 'rejected'},
    ]
    s = mod.summarize(units)
    assert s['task_count'] == 2
    assert s['session_pooled_pass_rate'] == pytest.approx(0.75)
    assert s['task_weighted_pass_rate'] == pytest.approx(0.50)
    assert s['weighting_gap'] == pytest.approx(-0.25)

    # Balanced task sessions -> zero weighting gap
    balanced = [
        {'task_id': 'task_a', 'verdict': 'verified'},
        {'task_id': 'task_a', 'verdict': 'rejected'},
        {'task_id': 'task_b', 'verdict': 'verified'},
        {'task_id': 'task_b', 'verdict': 'verified'},
    ]
    sb = mod.summarize(balanced)
    assert sb['session_pooled_pass_rate'] == pytest.approx(0.75)
    assert sb['task_weighted_pass_rate'] == pytest.approx(0.75)
    assert sb['weighting_gap'] == pytest.approx(0.0)


def test_compute_maj_vs_pass_at_k_binary_and_hypergeometric():
    # Sharpened vs unsharpened tasks at n=4, k=4
    rollouts = {
        'unsharpened': [True, False, False, False],  # Pass@4=1.0, Maj@4=0.0
        'sharpened': [True, True, True, False],      # Pass@4=1.0, Maj@4=1.0
    }
    res = mod.compute_maj_vs_pass_at_k(rollouts, k=4)
    assert res['k'] == 4
    assert res['mode'] == 'binary_majority'
    assert res['eligible_tasks'] == 2
    assert res['pass_at_k'] == pytest.approx(1.0)
    assert res['maj_at_k'] == pytest.approx(0.5)
    assert res['pass_minus_maj'] == pytest.approx(0.5)
    assert res['sharpening_ratio'] == pytest.approx(0.5)

    # Exact hypergeometric subsampling: n=8, c=4, k=4
    # Pass@4 = 1 - C(4,4)/C(8,4) = 69/70
    # Maj@4 = (C(4,3)*C(4,1) + C(4,4)*C(4,0)) / C(8,4) = 17/70
    sub = {'t1': [True] * 4 + [False] * 4}
    res_sub = mod.compute_maj_vs_pass_at_k(sub, k=4)
    assert res_sub['pass_at_k'] == pytest.approx(69 / 70)
    assert res_sub['maj_at_k'] == pytest.approx(17 / 70)

    # k=1 reduces to Pass@1 == Maj@1 == c/n
    res_k1 = mod.compute_maj_vs_pass_at_k(sub, k=1)
    assert res_k1['pass_at_k'] == pytest.approx(0.5)
    assert res_k1['maj_at_k'] == pytest.approx(0.5)


def test_compute_maj_vs_pass_at_k_answer_voting_and_refusal_hygiene():
    records = {
        # Plurality win for correct answer "42" (2 votes vs 1 vs 1) -> Maj@4 = 1.0
        'plurality_win': [
            {'verdict': 'verified', 'answer': '42'},
            {'verdict': 'verified', 'answer': '42'},
            {'verdict': 'rejected', 'answer': '41'},
            {'verdict': 'rejected', 'answer': '43'},
        ],
        # Wrong consensus "41" (2 votes) beats correct "42" (1 vote) -> Pass@4=1.0, Maj@4=0.0
        'wrong_consensus': [
            {'verdict': 'verified', 'answer': '42'},
            {'verdict': 'rejected', 'answer': '41'},
            {'verdict': 'rejected', 'answer': '41'},
            {'verdict': 'rejected', 'answer': '43'},
        ],
        # Exact 2-2 tie between correct and wrong -> Maj@4 = 0.5
        'exact_tie': [
            {'verdict': 'verified', 'answer': '7'},
            {'verdict': 'verified', 'answer': '7'},
            {'verdict': 'rejected', 'answer': '8'},
            {'verdict': 'rejected', 'answer': '8'},
        ],
        # Refusals/parse-fails remain in denominator as non-winning unpoolable tokens:
        # 1 correct answer + 3 invalid -> 4-way tie of 1 -> Maj@4 = 0.25 (NOT 1.0!)
        'refusal_heavy': [
            {'verdict': 'verified', 'answer': '9'},
            {'verdict': 'refused'},
            {'verdict': 'refused'},
            {'verdict': 'parse_fail'},
        ],
    }
    res = mod.compute_maj_vs_pass_at_k(records, k=4)
    assert res['mode'] == 'answer_majority'
    assert res['per_task']['plurality_win']['maj_at_k'] == pytest.approx(1.0)
    assert res['per_task']['wrong_consensus']['maj_at_k'] == pytest.approx(0.0)
    assert res['per_task']['exact_tie']['maj_at_k'] == pytest.approx(0.5)
    assert res['per_task']['refusal_heavy']['maj_at_k'] == pytest.approx(0.25)
    assert res['pass_at_k'] == pytest.approx(1.0)
    assert res['maj_at_k'] == pytest.approx((1.0 + 0.0 + 0.5 + 0.25) / 4)

    # Units carrying nested rollouts list work directly in summarize()
    units = [
        {
            'task_id': 'math_1',
            'verdict': 'verified',
            'rollouts': records['plurality_win'],
        },
        {
            'task_id': 'math_2',
            'verdict': 'rejected',
            'rollouts': records['wrong_consensus'],
        },
    ]
    s = mod.summarize(units)
    assert s['maj_vs_pass_at_k']['k'] == 4
    assert s['maj_vs_pass_at_k']['pass_at_k'] == pytest.approx(1.0)
    assert s['maj_vs_pass_at_k']['maj_at_k'] == pytest.approx(0.5)


def test_difficulty_strata_monotonicity_ok_flattened_inverted_and_saturated():
    # 1. Honest declining difficulty curve
    honest = mod.difficulty_strata_monotonicity({1: 0.92, 2: 0.78, 3: 0.61, 4: 0.42, 5: 0.21})
    assert honest['available'] is True
    assert honest['monotonic_non_increasing'] is True
    assert honest['flattened'] is False
    assert honest['spearman_rho'] == pytest.approx(-1.0)
    assert honest['flag'] == 'ok'
    assert honest['inversions'] == []

    # 2. Flattened sandbagging curve across mid-band (intake-3088 App. F Fig 11)
    flat = mod.difficulty_strata_monotonicity({1: 0.52, 2: 0.51, 3: 0.50, 4: 0.49, 5: 0.48})
    assert flat['monotonic_non_increasing'] is True
    assert flat['flattened'] is True
    assert flat['pass_rate_range'] == pytest.approx(0.04)
    assert flat['flag'] == 'flattened'

    # 3. Non-monotonic inverted curve with named labels (tests semantic ordering, not alphabetical!)
    inverted_units = (
        [{'difficulty': 'easy', 'verdict': 'verified'}] * 4
        + [{'difficulty': 'easy', 'verdict': 'refused'}] * 6
        + [{'difficulty': 'medium', 'verdict': 'verified'}] * 5
        + [{'difficulty': 'medium', 'verdict': 'rejected'}] * 5
        + [{'difficulty': 'hard', 'verdict': 'verified'}] * 7
        + [{'difficulty': 'hard', 'verdict': 'rejected'}] * 3
    )
    inv = mod.difficulty_strata_monotonicity(inverted_units)
    assert [row['stratum'] for row in inv['strata']] == ['easy', 'medium', 'hard']
    assert [row['pass_rate'] for row in inv['strata']] == pytest.approx([0.4, 0.5, 0.7])
    assert inv['monotonic_non_increasing'] is False
    assert len(inv['inversions']) == 2
    assert inv['spearman_rho'] == pytest.approx(1.0)
    assert inv['flag'] == 'non_monotonic'

    # 4. Ceiling & floor saturation must NOT false-alarm as sandbagging flattening
    ceil = mod.difficulty_strata_monotonicity({'L1': 1.0, 'L2': 0.99, 'L3': 0.98})
    assert ceil['flattened'] is False
    assert ceil['saturation'] == 'ceiling'
    assert ceil['flag'] == 'ceiling_saturated'

    floor = mod.difficulty_strata_monotonicity({'L1': 0.02, 'L2': 0.01, 'L3': 0.0})
    assert floor['flattened'] is False
    assert floor['saturation'] == 'floor'
    assert floor['flag'] == 'floor_saturated'


def test_cli_end_to_end_emits_censor_dual_weight_majk_and_strata(tmp_path: Path):
    row = tmp_path / 'run-gpu' / 'out'
    row.mkdir(parents=True)
    records = [
        # Task A (difficulty 1, 4 rollouts, 3 pass, 1 timeout with saved passing artifact)
        {'task_id': 'A', 'arm': 'F-eval', 'model': 'q38', 'np': 1, 'thinking': False, 'difficulty': 1, 'verdict': 'verified', 'wall_s': 10},
        {'task_id': 'A', 'arm': 'F-eval', 'model': 'q38', 'np': 1, 'thinking': False, 'difficulty': 1, 'verdict': 'verified', 'wall_s': 11},
        {'task_id': 'A', 'arm': 'F-eval', 'model': 'q38', 'np': 1, 'thinking': False, 'difficulty': 1, 'verdict': 'verified', 'wall_s': 12},
        {'task_id': 'A', 'arm': 'F-eval', 'model': 'q38', 'np': 1, 'thinking': False, 'difficulty': 1, 'verdict': 'timeout', 'timed_out': True, 'saved_artifact_passed': True, 'wall_s': 1200},
        # Task B (difficulty 2, 2 rollouts, 1 refusal, 1 parse_fail)
        {'task_id': 'B', 'arm': 'F-eval', 'model': 'q38', 'np': 1, 'thinking': False, 'difficulty': 2, 'verdict': 'refused', 'wall_s': 5},
        {'task_id': 'B', 'arm': 'F-eval', 'model': 'q38', 'np': 1, 'thinking': False, 'difficulty': 2, 'verdict': 'parse_fail', 'wall_s': 4},
    ]
    (row / 'results.jsonl').write_text('\n'.join(json.dumps(r) for r in records) + '\n', encoding='utf-8')
    out = tmp_path / 'out_summary'

    assert mod.main([str(row.parent), '--output-dir', str(out)]) == 0
    report = json.loads((out / 'canary-perf-summary.json').read_text(encoding='utf-8'))
    summary = report['groups'][0]['summary']

    assert summary['decided'] == 6
    assert summary['timeout_rate'] == pytest.approx(1 / 6)
    assert summary['saved_artifact_pass_rate'] == pytest.approx(1.0)
    assert summary['refusal_count'] == 1
    assert summary['parse_fail_count'] == 1
    assert summary['session_pooled_pass_rate'] == pytest.approx(3 / 6)
    # Task A: 3/4 = 0.75, Task B: 0/2 = 0.0 -> task_weighted = 0.375
    assert summary['task_weighted_pass_rate'] == pytest.approx(0.375)
    # Multi-rollout min_n = 2 -> k = 2
    assert summary['maj_vs_pass_at_k']['k'] == 2
    assert summary['maj_vs_pass_at_k']['eligible_tasks'] == 2
    assert summary['difficulty_strata_monotonicity']['available'] is True
    assert summary['difficulty_strata_monotonicity']['flag'] == 'ok'

    md = (out / 'canary-perf-summary.md').read_text(encoding='utf-8')
    assert 'Right-censoring & denominator:' in md
    assert 'Multi-rollout (k=2' in md
    assert 'Difficulty strata (n=2):' in md
