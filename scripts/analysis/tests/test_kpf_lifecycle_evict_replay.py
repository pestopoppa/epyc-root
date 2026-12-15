import importlib.util
import sys
from pathlib import Path

import pytest

PATH = Path(__file__).resolve().parents[1] / 'kpf_lifecycle_evict_replay.py'
SPEC = importlib.util.spec_from_file_location('kpf_lifecycle_replay', PATH)
m = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = m
SPEC.loader.exec_module(m)


def event(kind, owner='a', **kw):
    return {'kind': kind, 'owner': owner, **kw}


@pytest.mark.parametrize('policy', m.POLICIES)
def test_reuse(policy):
    replay = m.Replay(policy, 'partial', 20)
    result = replay.run([event('start', tokens=[1, 2, 3]), event('finish'),
                         event('start', tokens=[1, 2, 4]), event('finish')])
    assert result['re_prefill_tokens'] == 4
    assert result['slot_hits'] == 1
    assert result['active_slot_cancellations'] == 0


@pytest.mark.parametrize('mode,remaining', [('whole', ()), ('partial', (1, 2))])
def test_rewrite_erase_modes(mode, remaining):
    replay = m.Replay(m.POLICIES[1], mode, 20)
    replay.run([event('start', tokens=[1, 2, 3, 4]), event('finish'), event('rewrite', keep=2)])
    assert replay.slots['a'].tokens if remaining else 'a' not in replay.slots
    if remaining:
        assert replay.slots['a'].tokens == remaining


@pytest.mark.parametrize('policy', [m.POLICIES[1], m.POLICIES[3]])
def test_rewrite_guards(policy):
    replay = m.Replay(policy, 'whole', 20)
    replay.event(event('start', tokens=[1, 2]))
    replay.event(event('rewrite', keep=1))
    assert replay.slots['a'].active and replay.slots['a'].tokens == (1, 2)
    replay.event(event('finish', branch=True))
    replay.event(event('rewrite', keep=1))
    assert replay.slots['a'].tokens == (1, 2)
    assert replay.blocked_guards == 2 and replay.cancellations == 0


@pytest.mark.parametrize('policy,reclaimed', [(m.POLICIES[0], False), (m.POLICIES[1], False),
                                             (m.POLICIES[2], True), (m.POLICIES[3], True)])
def test_subagent_completion(policy, reclaimed):
    replay = m.Replay(policy, 'whole', 20)
    replay.run([event('start', tokens=[1, 2]), event('finish', subagent=True)])
    assert ('a' not in replay.slots) == reclaimed


def test_branch_completion_is_not_reclaimed():
    replay = m.Replay(m.POLICIES[3], 'whole', 20)
    replay.run([event('start', tokens=[1]), event('finish', subagent=True, branch=True)])
    assert replay.slots['a'].branch and replay.blocked_guards == 1


def test_capacity_never_evicts_active_or_branch():
    replay = m.Replay(m.POLICIES[0], 'whole', 3)
    replay.event(event('start', tokens=[1, 2, 3]))
    with pytest.raises(ValueError, match='insufficient idle'):
        replay.event(event('start', 'b', tokens=[4]))
    assert replay.slots['a'].active and replay.cancellations == 0


@pytest.mark.parametrize('candidate,cancellations,expected', [(85, 0, 'GO'), (86, 0, 'DROP'), (84, 1, 'DROP'), (100, 0, 'DROP')])
def test_verdict(candidate, cancellations, expected):
    assert m.verdict(100, candidate, cancellations)[0] == expected


def test_receipt_reproducible():
    params = {'instruction_token_count': 100, 'eval_concurrency': 3, 'trial_id': 1, 'line_sha256': 'x'}
    first = m.build_receipt(params)
    assert first == m.build_receipt(params)
    assert set(first['workloads']) == {'whole', 'partial'}
    assert all(r['active_slot_cancellations'] == 0 for mode in first['totals'].values() for r in mode.values())
