import pytest

from scripts.eval.frozen_manifest_contamination_audit import (
    byte_span_record,
    clustered_bootstrap,
    make_manifest,
    overlap_mask,
    validate_masks,
)


def test_byte_span_and_timestamp_provenance():
    manifest = make_manifest(
        [{"id": "x", "repository": "r", "bytes": b"0123456789", "start": 2, "end": 7}],
        published_at="2026-01-02T00:00:00Z", collected_at="2026-12-23T00:00:00Z", corpora={},
    )
    item = manifest["items"][0]
    assert item["byte_span"] == byte_span_record(b"0123456789", 2, 7)
    assert item["published_at"] and item["collected_at"]


def test_overlap_exact_partial_and_unknown_exposure():
    assert overlap_mask(b"abcdefgh", b"abcdefgh", n=4)["exact"]
    assert overlap_mask(b"abcdefgh", b"----cdef----", n=4)["partial"]
    assert overlap_mask(b"abcdefgh", None)["state"] == "unknown_exposure"


def test_identical_fixed_masks_and_clean_control_guard():
    a = [{"id": "contam", "exclude": True}, {"id": "clean", "exclude": False}]
    validate_masks({"a": a, "b": [dict(x) for x in a]}, {"clean"})
    with pytest.raises(ValueError, match="clean controls"):
        validate_masks({"a": [{"id": "clean", "exclude": True}]}, {"clean"})
    with pytest.raises(ValueError, match="differs"):
        validate_masks({"a": a, "b": [{"id": "contam", "exclude": False}, a[1]]})


def test_repository_clustered_bootstrap_is_reproducible():
    rows = [
        {"repository": "r1", "arm_a_nll": 2, "arm_b_nll": 1},
        {"repository": "r2", "arm_a_nll": 4, "arm_b_nll": 2},
    ]
    first = clustered_bootstrap(rows, replicates=100, seed=7)
    assert first == clustered_bootstrap(rows, replicates=100, seed=7)
    assert first["estimate"] == 1.5
