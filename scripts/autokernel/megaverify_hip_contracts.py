"""Offline HIP task/link contract replay; original code inspired by MegaVerify.

Each task is one active lane, with wave64 identity retained in diagnostics.
Trace order alone never establishes happens-before. Only lane program order,
full CTA barriers and reads-from release/acquire synchronization merge clocks.
Addresses are caller-supplied alias classes; all atomics have device scope.
This bounded trace checker is not a HIP compiler or an exhaustive model checker.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

Actor = tuple[int, int]
Clock = dict[Actor, int]
ORDERS = {"relaxed", "acquire", "release", "acq_rel", "seq_cst"}
ACQUIRE = {"acquire", "acq_rel", "seq_cst"}
RELEASE = {"release", "acq_rel", "seq_cst"}
ATOMIC = {"atomicAdd", "atomicCAS", "atomicExch", "signal", "poll"}
OPS = ATOMIC | {"read", "write", "barrier", "fence", "grid_sync"}


def _merge(target: Clock, source: Clock) -> None:
    for actor, epoch in source.items():
        target[actor] = max(target.get(actor, 0), epoch)


def _before(left: Clock, right: Clock) -> bool:
    return all(epoch <= right.get(actor, 0) for actor, epoch in left.items())


@dataclass(frozen=True)
class Event:
    op: str
    resource: str = ""
    space: str = "global"
    order: str = "relaxed"
    value: int = 1
    expected: int = 0


@dataclass(frozen=True)
class Task:
    cta_id: int
    lane_id: int
    events: tuple[Event, ...]

    @property
    def actor(self) -> Actor:
        return self.cta_id, self.lane_id


@dataclass(frozen=True)
class Link:
    """A single writer transfers read permission on payload via counter epochs."""

    counter: str
    payload: str
    producer: Actor
    consumers: tuple[Actor, ...]


@dataclass(frozen=True)
class Residency:
    grid_ctas: int
    ctas_per_cu: int = 1
    num_cus: int = 104

    def __post_init__(self) -> None:
        if min(self.grid_ctas, self.ctas_per_cu, self.num_cus) <= 0:
            raise ValueError("grid_ctas, ctas_per_cu and num_cus must be positive")

    @property
    def max_resident_ctas(self) -> int:
        return self.num_cus * self.ctas_per_cu

    @classmethod
    def from_resources(
        cls, grid_ctas: int, threads_per_cta: int, vgprs_per_thread: int,
        lds_bytes_per_cta: int, num_cus: int = 104,
    ) -> Residency:
        """gfx90a resource estimate: 4 SIMDs, 8 wave64/SIMD, 64 KiB LDS/CU.

        Each SIMD has 16K 32-bit VGPRs; allocation rounds to four VGPRs/lane.
        Wave slots are pooled across four SIMDs. Hardware launch constraints
        or compiler metadata may further reduce this estimate: pass that known
        ctas_per_cu explicitly when available.
        """
        if not 1 <= threads_per_cta <= 1024 or not 1 <= vgprs_per_thread <= 256:
            raise ValueError("invalid thread or VGPR count")
        if not 0 <= lds_bytes_per_cta <= 65536:
            raise ValueError("invalid LDS allocation")
        waves = (threads_per_cta + 63) // 64
        vgprs = ((vgprs_per_thread + 3) // 4) * 4
        waves_per_simd = min(8, 16384 // (64 * vgprs))
        wave_limit = (4 * waves_per_simd) // waves
        lds = ((lds_bytes_per_cta + 511) // 512) * 512
        lds_limit = 65536 // lds if lds else 16
        capacity = min(16, wave_limit, lds_limit)
        if capacity == 0:
            raise ValueError("CTA cannot reside on gfx90a")
        return cls(grid_ctas, capacity, num_cus)


@dataclass(frozen=True)
class Kernel:
    tasks: tuple[Task, ...]
    residency: Residency
    threads_per_cta: int = 1
    links: tuple[Link, ...] = ()
    cooperative: bool = False


@dataclass(frozen=True)
class Violation:
    violation_kind: str
    cta_id: int | None
    lane_id: int | None
    resource: str
    detail: str


@dataclass(frozen=True)
class WavefrontClock:
    cta_id: int
    wavefront_id: int
    epochs: tuple[tuple[Actor, int], ...]


@dataclass(frozen=True)
class VerificationResult:
    violations: tuple[Violation, ...]
    executed_events: int
    max_resident_ctas: int
    wavefront_clocks: tuple[WavefrontClock, ...] = ()

    @property
    def passed(self) -> bool:
        return not self.violations


@dataclass
class _Lane:
    task: Task
    pc: int = 0
    clock: Clock = field(default_factory=dict)
    release_fence: Clock = field(default_factory=dict)
    observed_release: Clock = field(default_factory=dict)


@dataclass
class _Counter:
    value: int = 0
    publication: Clock = field(default_factory=dict)


def verify(kernel: Kernel) -> VerificationResult:
    """Replay finite programs, returning races, permission faults and deadlocks.

    Missing lane programs are inactive *programs*, not inactive threads: their
    lanes still owe every CTA barrier. Unlisted CTAs have empty programs.
    Polls block until their threshold is reached; no timeout or GPU is involved.
    """
    violations: list[Violation] = []
    executed = 0
    residency = kernel.residency
    # Diagnostic wave clocks aggregate lane epochs, but never synchronize lanes:
    # wave64 membership alone is not a memory-ordering edge.
    wave_clocks: dict[Actor, Clock] = {}

    def report(kind: str, actor: Actor | None, resource: str, detail: str) -> None:
        cta, lane = actor if actor is not None else (None, None)
        violation = Violation(kind, cta, lane, resource, detail)
        if violation not in violations:
            violations.append(violation)

    def result() -> VerificationResult:
        snapshots = tuple(WavefrontClock(cta, wave, tuple(sorted(clock.items())))
                          for (cta, wave), clock in sorted(wave_clocks.items()))
        return VerificationResult(tuple(violations), executed,
                                  residency.max_resident_ctas, snapshots)

    def invalid(detail: str) -> VerificationResult:
        report("invalid_contract", None, "contract", detail)
        return result()

    if not 1 <= kernel.threads_per_cta <= 1024:
        return invalid("threads_per_cta must be in [1, 1024]")
    actors = {task.actor for task in kernel.tasks}
    if len(actors) != len(kernel.tasks):
        return invalid("duplicate task/lane")
    for task in kernel.tasks:
        if not (0 <= task.cta_id < residency.grid_ctas
                and 0 <= task.lane_id < kernel.threads_per_cta):
            return invalid("task outside grid or workgroup")
        for event in task.events:
            if event.op not in OPS or event.order not in ORDERS:
                return invalid("unknown operation or memory ordering")
            if event.space not in {"global", "lds"}:
                return invalid("unknown address space")
            if event.op in ATOMIC and event.space != "global":
                return invalid("cross-workgroup counters require global space")
            if event.op == "signal" and event.order in {"acquire", "acq_rel"}:
                return invalid("signal is a store; acquire/acq_rel is invalid")
            if event.op == "poll" and event.order in {"release", "acq_rel"}:
                return invalid("poll is a load; release/acq_rel is invalid")
            if event.op in {"signal", "poll"} and event.value <= 0:
                return invalid("epoch thresholds must be positive")
            if event.op in {"read", "write"} | ATOMIC and not event.resource:
                return invalid("memory operation needs an alias-class resource")
    links = {link.counter: link for link in kernel.links}
    if len(links) != len(kernel.links):
        return invalid("duplicate link counter")
    for link in kernel.links:
        if not link.counter or not link.payload or not link.consumers:
            return invalid("link requires counter, payload and consumers")
        if any(not (0 <= c < residency.grid_ctas and 0 <= l < kernel.threads_per_cta)
               for c, l in (link.producer, *link.consumers)):
            return invalid("link actor outside grid or workgroup")
    grid_sync = kernel.cooperative or any(
        event.op == "grid_sync" for task in kernel.tasks for event in task.events
    )
    if grid_sync and residency.grid_ctas > residency.max_resident_ctas:
        report("cooperative_oversubscription", None, "grid",
               "cooperative grid exceeds simultaneous CTA residency")
        return result()

    tasks = {task.actor: task for task in kernel.tasks}
    # Materialize only mentioned CTAs, including every lane for barrier membership.
    ctas = sorted({task.cta_id for task in kernel.tasks})
    lanes = [_Lane(tasks.get((cta, lane), Task(cta, lane, ())))
             for cta in ctas for lane in range(kernel.threads_per_cta)]
    counters: dict[str, _Counter] = {}
    counter_producers: dict[str, set[Actor]] = {}
    for task in kernel.tasks:
        for event in task.events:
            if event.op in ATOMIC - {"poll"}:
                counter_producers.setdefault(event.resource, set()).add(task.actor)
    # Store every read/write epoch: replay order must never hide WAR or WAW races.
    accesses: dict[tuple[str, int | None, str], list[tuple[Actor, str, Clock]]] = {}

    def current(lane: _Lane) -> Event | None:
        return lane.task.events[lane.pc] if lane.pc < len(lane.task.events) else None

    def tick(lane: _Lane) -> None:
        actor = lane.task.actor
        lane.clock[actor] = lane.clock.get(actor, 0) + 1

    def snapshot(lane: _Lane) -> None:
        cta, thread = lane.task.actor
        _merge(wave_clocks.setdefault((cta, thread // 64), {}), lane.clock)

    while True:
        unfinished_ctas = sorted({lane.task.cta_id for lane in lanes if current(lane)})
        if not unfinished_ctas:
            break
        resident = set(unfinished_ctas[:residency.max_resident_ctas])
        progressed = False
        for lane in lanes:
            event = current(lane)
            if event is None or lane.task.cta_id not in resident:
                continue
            actor = lane.task.actor
            if event.op in {"barrier", "grid_sync"}:
                group = [other for other in lanes if event.op == "grid_sync"
                         or other.task.cta_id == lane.task.cta_id]
                if event.op == "grid_sync" and len(ctas) != residency.grid_ctas:
                    continue
                # Resource identifies the static barrier site; PC distinguishes
                # repeated visits via program order and advancing the entire group.
                if not all(current(other) is not None
                           and current(other).op == event.op
                           and current(other).resource == event.resource for other in group):
                    continue
                joined: Clock = {}
                for other in group:
                    tick(other)
                    _merge(joined, other.clock)
                for other in group:
                    _merge(other.clock, joined)
                    snapshot(other)
                    other.pc += 1
                executed += len(group)
                progressed = True
                continue
            counter = counters.setdefault(event.resource, _Counter())
            link = links.get(event.resource)
            if event.op == "poll" and counter.value < event.value:
                producers = ({link.producer} if link else
                             counter_producers.get(event.resource, set()))
                if (producers and residency.grid_ctas > residency.max_resident_ctas
                        and actor[0] < residency.max_resident_ctas
                        and all(producer[0] >= residency.max_resident_ctas
                                for producer in producers)):
                    report("nonresident_cta_deadlock", actor, event.resource,
                           f"resident CTA polls producer CTAs "
                           f"{sorted({producer[0] for producer in producers})}; "
                           f"max_resident_ctas={residency.max_resident_ctas}")
                    return result()
                continue
            tick(lane)
            if event.op in {"read", "write"}:
                for permission in kernel.links:
                    if permission.payload == event.resource and event.space == "global":
                        allowed = ((permission.producer,) if event.op == "write"
                                   else (permission.producer, *permission.consumers))
                        if actor not in allowed:
                            report("permission_violation", actor, event.resource,
                                   "task has no payload permission on this link")
                key = (event.space, actor[0] if event.space == "lds" else None, event.resource)
                history = accesses.setdefault(key, [])
                for previous_actor, previous_op, epoch in history:
                    if (previous_actor != actor and "write" in {previous_op, event.op}
                            and not _before(epoch, lane.clock)):
                        kind = ("RAW" if previous_op == "write" and event.op == "read"
                                else "WAR" if previous_op == "read" else "WAW")
                        report(f"{event.space}_data_race", actor, event.resource,
                               f"{kind} against CTA/lane {previous_actor}; "
                               f"wave64={actor[1] // 64}, no happens-before edge")
                history.append((actor, event.op, lane.clock.copy()))
            elif event.op == "fence":
                if event.order in ACQUIRE:
                    _merge(lane.clock, lane.observed_release)
                if event.order in RELEASE:
                    lane.release_fence = lane.clock.copy()
            elif event.op in ATOMIC:
                if link and ((event.op == "poll" and actor not in link.consumers)
                             or (event.op != "poll" and actor != link.producer)):
                    report("permission_violation", actor, event.resource,
                           "task lacks counter producer/consumer permission")
                # Every atomic reads the current modification (poll is a load).
                if event.op != "signal":
                    _merge(lane.observed_release, counter.publication)
                    if event.order in ACQUIRE:
                        _merge(lane.clock, counter.publication)
                writes = event.op not in {"poll", "atomicCAS"} or (
                    event.op == "atomicCAS" and counter.value == event.expected)
                if writes:
                    if event.op == "signal" and event.value <= counter.value:
                        report("nonmonotonic_epoch", actor, event.resource,
                               f"epoch {event.value} does not advance {counter.value}")
                    if event.op == "atomicAdd":
                        counter.value += event.value
                    else:
                        counter.value = event.value
                    # RMWs retain release-sequence publication; a plain store
                    # replaces it. Failed CAS never modifies or publishes.
                    publication = (counter.publication.copy()
                                   if event.op != "signal" else {})
                    _merge(publication, lane.release_fence)
                    if event.order in RELEASE:
                        _merge(publication, lane.clock)
                    counter.publication = publication
            snapshot(lane)
            lane.pc += 1
            executed += 1
            progressed = True
        if not progressed:
            for lane in lanes:
                event = current(lane)
                if event is None or lane.task.cta_id not in resident:
                    continue
                if event.op in {"barrier", "grid_sync"}:
                    report("divergent_barrier_deadlock", lane.task.actor, event.resource,
                           "not all active threads reach the same barrier generation/site")
                else:
                    report("unreachable_epoch_deadlock", lane.task.actor, event.resource,
                           f"waits for epoch {event.value}; observed "
                           f"{counters[event.resource].value}; no runnable producer")
            break
    return result()


def fused_lds_fixture(bug: str | None = None) -> Kernel:
    """Canonical clean tile, missing barrier, or divergent barrier."""
    if bug not in {None, "missing_barrier", "divergent_barrier"}:
        raise ValueError("unknown LDS fixture")
    barrier = (Event("barrier", "tile_ready"),)
    producer_barrier = () if bug == "missing_barrier" else barrier
    consumer_barrier = () if bug in {"missing_barrier", "divergent_barrier"} else barrier
    return Kernel((
        Task(0, 0, (Event("write", "tile", "lds"), *producer_barrier)),
        Task(0, 1, (*consumer_barrier, Event("read", "tile", "lds"))),
    ), Residency(1), threads_per_cta=2)


def persistent_fixture(bug: str | None = None) -> Kernel:
    """Counter publication plus 104-CU scheduling counterexamples."""
    if bug not in {None, "missing_release", "missing_acquire", "unreachable_epoch",
                   "nonresident", "safe_oversubscribed"}:
        raise ValueError("unknown persistent fixture")
    producer, consumer, grid = (0, 0), (1, 0), 2
    if bug == "nonresident":
        producer, consumer, grid = (150, 0), (0, 0), 208
    elif bug == "safe_oversubscribed":
        consumer, grid = (150, 0), 208
    release = "relaxed" if bug == "missing_release" else "release"
    acquire = "relaxed" if bug == "missing_acquire" else "acquire"
    tasks = (
        Task(*producer, (Event("write", "payload"),
                         Event("signal", "epoch", order=release))),
        Task(*consumer, (Event("poll", "epoch", order=acquire,
                               value=2 if bug == "unreachable_epoch" else 1),
                         Event("read", "payload"))),
    )
    if grid == 208:
        tasks += tuple(Task(cta, 0, (Event("fence"),)) for cta in range(grid)
                       if cta not in {producer[0], consumer[0]})
    return Kernel(tasks, Residency(grid), links=(Link("epoch", "payload", producer,
                                                    (consumer,)),))


def atomic_reduction_fixture(bug: str | None = None) -> Kernel:
    """Acq_rel RMW reduction chain transferring ordinary payload ownership."""
    if bug not in {None, "relaxed"}:
        raise ValueError("unknown atomic fixture")
    order = "relaxed" if bug else "acq_rel"
    base = persistent_fixture()
    return replace(base, links=(), tasks=(
        Task(0, 0, (Event("write", "payload"),
                    Event("atomicAdd", "sum", order=order))),
        Task(1, 0, (Event("fence"), Event("atomicAdd", "sum", order=order),
                    Event("read", "payload"))),
    ))
