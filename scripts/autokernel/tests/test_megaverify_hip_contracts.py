"""CPU-only counterexamples for the four HIP synchronization surfaces."""
import importlib.util
import sys
from dataclasses import replace
from pathlib import Path

import pytest

# Match standalone-script use without requiring a package installation.
_PATH = Path(__file__).resolve().parents[1] / "megaverify_hip_contracts.py"
_SPEC = importlib.util.spec_from_file_location("megaverify_hip_contracts", _PATH)
m = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = m
_SPEC.loader.exec_module(m)


def kinds(result):
    return {violation.violation_kind for violation in result.violations}


@pytest.mark.parametrize("builder", [m.fused_lds_fixture, m.persistent_fixture,
                                    m.atomic_reduction_fixture])
def test_canonical_clean_kernels(builder):
    result = m.verify(builder())
    assert result.passed, result.violations
    assert result.executed_events > 0
    assert result.max_resident_ctas == 104


@pytest.mark.parametrize("builder,bug,kind", [
    (m.fused_lds_fixture, "missing_barrier", "lds_data_race"),
    (m.fused_lds_fixture, "divergent_barrier", "divergent_barrier_deadlock"),
    (m.persistent_fixture, "missing_release", "global_data_race"),
    (m.persistent_fixture, "missing_acquire", "global_data_race"),
    (m.persistent_fixture, "unreachable_epoch", "unreachable_epoch_deadlock"),
    (m.persistent_fixture, "nonresident", "nonresident_cta_deadlock"),
    (m.atomic_reduction_fixture, "relaxed", "global_data_race"),
])
def test_canonical_bugs(builder, bug, kind):
    result = m.verify(builder(bug))
    assert not result.passed
    assert kind in kinds(result)


def test_safe_oversubscribed_forward_dependency():
    result = m.verify(m.persistent_fixture("safe_oversubscribed"))
    assert result.passed, result.violations


@pytest.mark.parametrize("first,second,expected", [
    ("write", "read", "RAW"), ("read", "write", "WAR"),
    ("write", "write", "WAW"), ("read", "read", None),
])
def test_lds_conflict_kinds(first, second, expected):
    kernel = m.Kernel((m.Task(0, 0, (m.Event(first, "tile", "lds"),)),
                       m.Task(0, 1, (m.Event(second, "tile", "lds"),))),
                      m.Residency(1), threads_per_cta=2)
    result = m.verify(kernel)
    if expected is None:
        assert result.passed
    else:
        violation, = result.violations
        assert violation.violation_kind == "lds_data_race"
        assert violation.cta_id == 0 and violation.lane_id == 1
        assert violation.resource == "tile" and expected in violation.detail


def test_same_wave_does_not_imply_barrier():
    assert "lds_data_race" in kinds(m.verify(m.fused_lds_fixture("missing_barrier")))


def test_wave64_boundary_and_repeated_barrier_epochs():
    tasks = []
    for lane in range(65):
        events = (
            m.Event("write", f"slot{lane}", "lds"), m.Event("barrier", "ready"),
            m.Event("read", f"slot{(lane + 1) % 65}", "lds"),
            m.Event("barrier", "consumed"),
        ) * 2
        tasks.append(m.Task(0, lane, events))
    result = m.verify(m.Kernel(tuple(tasks), m.Residency(1), threads_per_cta=65))
    assert result.passed, result.violations
    assert result.executed_events == 65 * 8
    assert {(clock.cta_id, clock.wavefront_id) for clock in result.wavefront_clocks} == {
        (0, 0), (0, 1),
    }
    # A full barrier propagates even the other wave's final lane epoch.
    assert all(dict(clock.epochs)[(0, 64)] == 8 for clock in result.wavefront_clocks)


def test_barrier_does_not_order_next_tile_overwrite_without_second_barrier():
    kernel = m.Kernel((
        m.Task(0, 0, (m.Event("write", "x", "lds"), m.Event("barrier", "b"),
                      m.Event("write", "x", "lds"))),
        m.Task(0, 1, (m.Event("barrier", "b"), m.Event("read", "x", "lds"))),
    ), m.Residency(1), threads_per_cta=2)
    assert "lds_data_race" in kinds(m.verify(kernel))


@pytest.mark.parametrize("consumer", [(), (m.Event("barrier", "other_site"),)])
def test_partial_or_mismatched_barrier(consumer):
    kernel = m.Kernel((m.Task(0, 0, (m.Event("barrier", "site"),)),
                       m.Task(0, 1, consumer)), m.Residency(1), threads_per_cta=2)
    assert "divergent_barrier_deadlock" in kinds(m.verify(kernel))


def test_omitted_lane_still_owes_barrier():
    kernel = m.Kernel((m.Task(0, 0, (m.Event("barrier", "site"),)),),
                      m.Residency(1), threads_per_cta=2)
    assert "divergent_barrier_deadlock" in kinds(m.verify(kernel))


def test_lds_is_scoped_per_cta():
    kernel = m.Kernel(tuple(m.Task(cta, 0, (m.Event("write", "tile", "lds"),))
                            for cta in range(2)), m.Residency(2))
    assert m.verify(kernel).passed


def test_release_fence_then_relaxed_signal():
    kernel = m.persistent_fixture("missing_release")
    producer, consumer = kernel.tasks
    producer = replace(producer, events=(producer.events[0],
                                        m.Event("fence", order="release"),
                                        producer.events[1]))
    result = m.verify(replace(kernel, tasks=(producer, consumer)))
    assert result.passed, result.violations


def test_relaxed_poll_then_acquire_fence():
    kernel = m.persistent_fixture("missing_acquire")
    producer, consumer = kernel.tasks
    consumer = replace(consumer, events=(consumer.events[0],
                                        m.Event("fence", order="acquire"),
                                        consumer.events[1]))
    assert m.verify(replace(kernel, tasks=(producer, consumer))).passed


def test_fence_before_payload_does_not_publish_future_write():
    kernel = m.persistent_fixture("missing_release")
    producer, consumer = kernel.tasks
    producer = replace(producer, events=(m.Event("fence", order="release"),
                                        *producer.events))
    assert "global_data_race" in kinds(m.verify(replace(kernel, tasks=(producer, consumer))))


def test_epoch_replay_rejects_stale_publication_of_next_payload():
    kernel = m.persistent_fixture()
    producer, consumer = kernel.tasks
    producer = replace(producer, events=(*producer.events, m.Event("write", "payload"),
                                        m.Event("signal", "epoch", value=2)))
    consumer = replace(consumer, events=(*consumer.events,
                                        m.Event("poll", "epoch", order="acquire", value=2),
                                        m.Event("read", "payload")))
    assert "global_data_race" in kinds(m.verify(replace(kernel, tasks=(producer, consumer))))


def test_nonmonotonic_epoch_rejected():
    task = m.Task(0, 0, (m.Event("signal", "epoch", value=2),
                         m.Event("signal", "epoch", value=1)))
    assert "nonmonotonic_epoch" in kinds(m.verify(m.Kernel((task,), m.Residency(1))))


@pytest.mark.parametrize("op", ["atomicAdd", "atomicCAS", "atomicExch"])
@pytest.mark.parametrize("order", ["acq_rel", "seq_cst", "relaxed"])
def test_atomic_operation_ordering(op, order):
    kernel = m.atomic_reduction_fixture()
    producer, consumer = kernel.tasks
    producer = replace(producer, events=(producer.events[0],
                                        m.Event(op, "sum", order=order)))
    consumer = replace(consumer, events=(consumer.events[0],
                                        m.Event(op, "sum", order=order, expected=1, value=2),
                                        consumer.events[-1]))
    result = m.verify(replace(kernel, tasks=(producer, consumer)))
    assert result.passed == (order != "relaxed"), result.violations


@pytest.mark.parametrize("producer_order,consumer_order,passed", [
    ("release", "acquire", True), ("release", "relaxed", False),
    ("relaxed", "acquire", False), ("acquire", "release", False),
])
def test_atomic_handoff_needs_both_sides(producer_order, consumer_order, passed):
    kernel = m.atomic_reduction_fixture()
    producer, consumer = kernel.tasks
    producer = replace(producer, events=(producer.events[0],
                                        m.Event("atomicExch", "sum", order=producer_order)))
    consumer = replace(consumer, events=(consumer.events[0],
                                        m.Event("atomicAdd", "sum", order=consumer_order),
                                        consumer.events[-1]))
    assert m.verify(replace(kernel, tasks=(producer, consumer))).passed == passed


def test_failed_cas_does_not_publish_release():
    kernel = m.persistent_fixture()
    producer, consumer = kernel.tasks
    producer = replace(producer, events=(producer.events[0],
                                        m.Event("atomicCAS", "epoch", order="release",
                                                expected=9, value=1)))
    result = m.verify(replace(kernel, tasks=(producer, consumer)))
    assert "unreachable_epoch_deadlock" in kinds(result)


def test_failed_acquire_cas_can_observe_release():
    kernel = m.atomic_reduction_fixture()
    producer, consumer = kernel.tasks
    consumer = replace(consumer, events=(consumer.events[0],
                                        m.Event("atomicCAS", "sum", order="acquire",
                                                expected=9), consumer.events[-1]))
    assert m.verify(replace(kernel, tasks=(producer, consumer))).passed


def test_relaxed_rmw_preserves_release_sequence():
    kernel = m.Kernel((
        m.Task(0, 0, (m.Event("write", "x"),
                      m.Event("atomicExch", "n", order="release"))),
        m.Task(1, 0, (m.Event("fence"), m.Event("atomicAdd", "n"))),
        m.Task(2, 0, (m.Event("poll", "n", order="acquire", value=2),
                      m.Event("read", "x"))),
    ), m.Residency(3))
    assert m.verify(kernel).passed


def test_relaxed_store_breaks_release_sequence():
    kernel = m.Kernel((
        m.Task(0, 0, (m.Event("write", "x"),
                      m.Event("signal", "n", order="release"))),
        m.Task(1, 0, (m.Event("fence"), m.Event("signal", "n", value=2))),
        m.Task(2, 0, (m.Event("poll", "n", order="acquire", value=2),
                      m.Event("read", "x"))),
    ), m.Residency(3))
    assert "global_data_race" in kinds(m.verify(kernel))


def test_unrelated_seq_cst_atomic_does_not_publish_payload():
    kernel = m.atomic_reduction_fixture()
    producer, consumer = kernel.tasks
    consumer = replace(consumer, events=(consumer.events[0],
                                        m.Event("atomicAdd", "other", order="seq_cst"),
                                        consumer.events[-1]))
    assert "global_data_race" in kinds(m.verify(replace(kernel, tasks=(producer, consumer))))


@pytest.mark.parametrize("op,resource", [("write", "payload"), ("read", "payload"),
                                        ("signal", "epoch"), ("poll", "epoch")])
def test_link_permissions(op, resource):
    kernel = m.persistent_fixture()
    intruder = m.Task(2, 0, (m.Event(op, resource),))
    result = m.verify(replace(kernel, tasks=(*kernel.tasks, intruder), residency=m.Residency(3)))
    assert "permission_violation" in kinds(result)


def test_nonresident_diagnostic_and_sparse_programs():
    kernel = m.persistent_fixture("nonresident")
    kernel = replace(kernel, tasks=kernel.tasks[:2])
    result = m.verify(kernel)
    violation, = result.violations
    assert violation.violation_kind == "nonresident_cta_deadlock"
    assert (violation.cta_id, violation.lane_id, violation.resource) == (0, 0, "epoch")
    assert "150" in violation.detail and "104" in violation.detail


def test_nonresident_counter_without_link_declaration():
    kernel = m.persistent_fixture("nonresident")
    result = m.verify(replace(kernel, links=(), tasks=kernel.tasks[:2]))
    assert kinds(result) == {"nonresident_cta_deadlock"}


def test_residency_boundary_and_two_ctas_per_cu():
    kernel = m.persistent_fixture("nonresident")
    result = m.verify(replace(kernel, residency=m.Residency(208, ctas_per_cu=2)))
    assert result.passed, result.violations
    assert result.max_resident_ctas == 208


@pytest.mark.parametrize("flag", [True, False])
def test_cooperative_oversubscription(flag):
    tasks = (m.Task(0, 0, (m.Event("grid_sync", "grid"),)),) if not flag else ()
    result = m.verify(m.Kernel(tasks, m.Residency(105), cooperative=flag))
    assert kinds(result) == {"cooperative_oversubscription"}


def test_clean_grid_sync_orders_payload():
    kernel = m.Kernel((
        m.Task(0, 0, (m.Event("write", "x"), m.Event("grid_sync", "g"))),
        m.Task(1, 0, (m.Event("grid_sync", "g"), m.Event("read", "x"))),
    ), m.Residency(2), cooperative=True)
    assert m.verify(kernel).passed


def test_partial_grid_sync_rejects():
    kernel = m.Kernel((m.Task(0, 0, (m.Event("grid_sync", "g"),)),), m.Residency(2))
    assert "divergent_barrier_deadlock" in kinds(m.verify(kernel))


@pytest.mark.parametrize("threads,vgprs,lds,capacity", [
    (256, 64, 65536, 1), (256, 64, 32768, 2),
    (256, 128, 0, 2), (1024, 64, 0, 1), (64, 256, 0, 4),
])
def test_gfx90a_resource_capacity(threads, vgprs, lds, capacity):
    residency = m.Residency.from_resources(208, threads, vgprs, lds)
    assert residency.ctas_per_cu == capacity
    assert residency.max_resident_ctas == 104 * capacity


@pytest.mark.parametrize("args", [(0, 1, 0), (1025, 1, 0), (64, 0, 0),
                                  (64, 300, 0), (64, 1, -1), (64, 1, 65537)])
def test_invalid_resource_allocations(args):
    with pytest.raises(ValueError):
        m.Residency.from_resources(1, *args)


@pytest.mark.parametrize("args", [(0,), (1, 0), (1, 1, 0), (-1,)])
def test_invalid_residency(args):
    with pytest.raises(ValueError):
        m.Residency(*args)


@pytest.mark.parametrize("event", [
    m.Event("unknown"), m.Event("poll", "x", order="release"),
    m.Event("signal", "x", order="acquire"), m.Event("poll", "x", value=0),
    m.Event("read", "x", space="unknown"), m.Event("write"),
    m.Event("atomicAdd", "x", order="consume"), m.Event("atomicAdd", "x", space="lds"),
])
def test_invalid_event_fails_closed(event):
    result = m.verify(m.Kernel((m.Task(0, 0, (event,)),), m.Residency(1)))
    assert kinds(result) == {"invalid_contract"}


@pytest.mark.parametrize("case", ["duplicate", "lane", "cta", "threads", "links", "link_actor"])
def test_invalid_topology(case):
    kernel = m.persistent_fixture()
    if case == "duplicate":
        kernel = replace(kernel, tasks=(*kernel.tasks, kernel.tasks[0]))
    elif case == "lane":
        kernel = replace(kernel, tasks=(m.Task(0, 1, ()),))
    elif case == "cta":
        kernel = replace(kernel, tasks=(m.Task(2, 0, ()),))
    elif case == "threads":
        kernel = replace(kernel, threads_per_cta=0)
    elif case == "links":
        kernel = replace(kernel, links=kernel.links * 2)
    else:
        kernel = replace(kernel, links=(replace(kernel.links[0], producer=(9, 0)),))
    assert kinds(m.verify(kernel)) == {"invalid_contract"}


def test_replay_is_deterministic_and_does_not_mutate_input():
    kernel = m.persistent_fixture("nonresident")
    assert m.verify(kernel) == m.verify(kernel)


@pytest.mark.parametrize("builder", [m.fused_lds_fixture, m.persistent_fixture,
                                    m.atomic_reduction_fixture])
def test_fixture_typos_rejected(builder):
    with pytest.raises(ValueError):
        builder("typo")
