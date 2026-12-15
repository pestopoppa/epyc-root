"""Offline verification primitives; callers must connect these to actual launches.

Timing uses independent ABBA blocks and a two-sided paired normal CI; its normal
approximation requires enough independent blocks and is not an anytime test.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import ceil, erfc, isfinite, sqrt
from statistics import NormalDist, mean, stdev


@dataclass
class GuardedBuffer:
    storage: bytearray
    guard_size: int
    output_size: int
    canary: int
    poison: int

    @property
    def output(self) -> memoryview:
        return memoryview(self.storage)[self.guard_size:self.guard_size + self.output_size]


def guarded_buffer(size: int, guard_size: int = 32, canary: int = 0xD3,
                   poison: int = 0xA5) -> GuardedBuffer:
    """Allocate two byte canaries and a pre-launch poisoned output region."""
    if size <= 0 or guard_size <= 0 or not (0 <= canary <= 255 and 0 <= poison <= 255):
        raise ValueError('invalid buffer parameters')
    return GuardedBuffer(bytearray([canary] * guard_size + [poison] * size +
                                   [canary] * guard_size), guard_size, size, canary, poison)


def validate_canaries(buf: GuardedBuffer) -> bool:
    return (len(buf.storage) == 2 * buf.guard_size + buf.output_size and
            buf.storage[:buf.guard_size] == bytes([buf.canary]) * buf.guard_size and
            buf.storage[-buf.guard_size:] == bytes([buf.canary]) * buf.guard_size)


def validate_poison(buf: GuardedBuffer, element_size: int = 1) -> bool:
    """Reject intact poison elements; legitimate poison-valued outputs need another sentinel/run."""
    if element_size <= 0 or buf.output_size % element_size:
        raise ValueError('invalid element size')
    out = bytes(buf.output)
    sentinel = bytes([buf.poison]) * element_size
    return all(out[i:i + element_size] != sentinel for i in range(0, len(out), element_size))


def odd_tail_shapes() -> tuple[tuple[int, int, int], ...]:
    """Independent M/N/K tails plus simultaneous and prime dimensions."""
    return ((63, 64, 64), (64, 65, 64), (64, 64, 67), (65, 67, 71), (127, 131, 137))


@dataclass(frozen=True)
class TimingResult:
    mean_difference: float
    p_value: float
    adjusted_alpha: float
    ci: tuple[float, float]
    rejected: bool


def holm_abba(blocks: Mapping[str, Sequence[Sequence[float]]], alpha: float = 0.05
              ) -> dict[str, TimingResult]:
    """Holm step-down two-sided paired normal CIs of A minus B, A1/B1/B2/A2.

    Positive differences favor B for latency. The returned intervals use the
    rank-specific Holm threshold; rejection also requires all earlier steps to
    reject. No correction for repeated interim looks or candidate selection.
    """
    if not blocks or not 0 < alpha < 1:
        raise ValueError('nonempty family and alpha in (0, 1) required')
    stats = {}
    for name, rows in blocks.items():
        if len(rows) < 2:
            raise ValueError('at least two independent ABBA blocks required')
        differences = []
        for row in rows:
            if len(row) != 4 or any(not isfinite(x) or x <= 0 for x in row):
                raise ValueError('ABBA timings must contain four finite positive values')
            a1, b1, b2, a2 = row
            differences.append((a1 + a2 - b1 - b2) / 2)
        avg = mean(differences)
        se = stdev(differences) / sqrt(len(differences))
        p = erfc(abs(avg / se) / sqrt(2)) if se else (0.0 if avg else 1.0)
        stats[name] = (avg, se, p)
    ordered = sorted(stats, key=lambda name: stats[name][2])
    results = {}
    active = True
    for rank, name in enumerate(ordered):
        avg, se, p = stats[name]
        level = alpha / (len(ordered) - rank)
        active = active and p <= level
        z = NormalDist().inv_cdf(1 - level / 2)
        results[name] = TimingResult(avg, p, level, (avg - z * se, avg + z * se), active)
    return results


L2_BYTES = 8 * 1024 * 1024
LDS_BYTES = 64 * 1024


def validate_l2_flush(size_bytes: int) -> bool:
    """Size is necessary, not proof the buffer was touched or the cache was cold."""
    return isinstance(size_bytes, int) and not isinstance(size_bytes, bool) and size_bytes > L2_BYTES


@dataclass(frozen=True)
class Occupancy:
    allocated_vgprs: int
    waves_per_simd: int
    lds_blocks_per_cu: int | None


def occupancy(vgprs: int, lds_bytes: int) -> Occupancy:
    """256-register wave64 budget model, 4-register allocation, 64 KiB LDS/CU.

    VGPR waves/SIMD and LDS blocks/CU are separate upper bounds; actual hardware
    occupancy also depends on workgroup geometry, allocation and other resources.
    """
    if (isinstance(vgprs, bool) or not isinstance(vgprs, int) or not 1 <= vgprs <= 256 or
            isinstance(lds_bytes, bool) or not isinstance(lds_bytes, int) or
            not 0 <= lds_bytes <= LDS_BYTES):
        raise ValueError('invalid VGPR or LDS requirement')
    allocated = ceil(vgprs / 4) * 4
    return Occupancy(allocated, 256 // allocated,
                     LDS_BYTES // lds_bytes if lds_bytes else None)


def occupancy_gate(baseline: Occupancy, candidate: Occupancy) -> bool:
    """Fail on either modeled resource cliff; advisory under runbook G2."""
    vgpr_ok = candidate.waves_per_simd >= baseline.waves_per_simd
    lds_ok = (baseline.lds_blocks_per_cu is None or
              candidate.lds_blocks_per_cu is None or
              candidate.lds_blocks_per_cu >= baseline.lds_blocks_per_cu)
    # Going from zero LDS to a finite bound may reduce occupancy; require review.
    if baseline.lds_blocks_per_cu is None and candidate.lds_blocks_per_cu is not None:
        lds_ok = False
    return vgpr_ok and lds_ok
