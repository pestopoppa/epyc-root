import importlib.util
import sys
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location('runbook_audit', Path(__file__).parents[1] / 'runbook_canary_abba_audit.py')
audit = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = audit
spec.loader.exec_module(audit)


def test_buffer_clean_and_unwritten():
    buf = audit.guarded_buffer(8)
    assert audit.validate_canaries(buf)
    assert not audit.validate_poison(buf, 4)
    buf.output[:] = b'abcdefgh'
    assert audit.validate_poison(buf, 4)
    assert audit.validate_canaries(buf)


@pytest.mark.parametrize('index', [0, -1])
def test_corrupt_guard(index):
    buf = audit.guarded_buffer(8)
    buf.storage[index] ^= 1
    assert not audit.validate_canaries(buf)


def test_partial_poison_element_and_invalid_size():
    buf = audit.guarded_buffer(8)
    buf.output[:4] = b'abcd'
    assert not audit.validate_poison(buf, 4)
    with pytest.raises(ValueError):
        audit.validate_poison(buf, 3)


def test_tail_shapes():
    shapes = audit.odd_tail_shapes()
    assert (63, 64, 64) in shapes and (64, 65, 64) in shapes and (64, 64, 67) in shapes
    assert (65, 67, 71) in shapes and (127, 131, 137) in shapes


def test_holm_blocks_naive_false_positive():
    # Differences 1.2 and 3.2: z=2.2, nominal p<.05 but >.025.
    rows = [(10 + d, 10, 10, 10 + d) for d in (1.2, 3.2)]
    neutral = [(10, 10, 10, 10), (10, 10, 10, 10)]
    result = audit.holm_abba({'candidate': rows, 'other': neutral})
    assert result['candidate'].p_value < .05
    assert not result['candidate'].rejected
    assert result['candidate'].ci[0] < 0


def test_holm_step_down_and_paired_direction():
    win = [(12, 10, 10, 12), (13, 10, 10, 13)]
    result = audit.holm_abba({'a': win, 'b': win})
    assert all(r.rejected and r.ci[0] > 0 for r in result.values())
    assert result['a'].adjusted_alpha == .025
    assert result['b'].adjusted_alpha == .05


@pytest.mark.parametrize('blocks', [{}, {'a': [(1, 2, 3, 4)]}, {'a': [(1, 2, 3, 0)] * 2}])
def test_bad_timing(blocks):
    with pytest.raises(ValueError):
        audit.holm_abba(blocks)


@pytest.mark.parametrize('size,expected', [(8 * 1024**2 - 1, False), (8 * 1024**2, False),
                                          (8 * 1024**2 + 1, True), (16 * 1024**2, True)])
def test_l2_flush(size, expected):
    assert audit.validate_l2_flush(size) is expected


@pytest.mark.parametrize('old,new', [(64, 65), (84, 85), (128, 129)])
def test_vgpr_cliffs(old, new):
    assert not audit.occupancy_gate(audit.occupancy(old, 16384), audit.occupancy(new, 16384))


def test_lds_cliff_and_clean():
    base = audit.occupancy(64, 16384)
    assert audit.occupancy_gate(base, audit.occupancy(64, 16384))
    assert not audit.occupancy_gate(base, audit.occupancy(64, 16385))
    assert not audit.occupancy_gate(audit.occupancy(64, 0), base)
    with pytest.raises(ValueError):
        audit.occupancy(64, 65537)
