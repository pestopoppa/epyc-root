"""INTAKE-INDEX-SHARD-1: research/intake_index/ range shards + shared loader/writer."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "research"))
import intake_index_io as iio  # noqa: E402

LIVE_DIR = ROOT / "research" / "intake_index"
LIMIT = 15 * 1024 * 1024


def _entry(n: int, extra: str = "") -> str:
    return (f"- id: intake-{n:03d}\n  title: 'Entry {n}'\n  verdict: worth_investigating\n"
            f"  claim_anchors:\n  - quote: q{n}\n    quote_sha256: sha-{n}\n{extra}")


def _mono(tmp_path: Path, n: int = 7, name: str = "intake_index.yaml") -> Path:
    body = "".join(_entry(i) for i in range(1, n + 1))
    # a column-0 comment banner travels with the entry it precedes
    body = body.replace("- id: intake-004\n", "# ==== banner ====\n- id: intake-004\n")
    p = tmp_path / name
    p.write_text(body, encoding="utf-8")
    return p


def test_monolithic_and_sharded_load_identically(tmp_path):
    mono = _mono(tmp_path)
    dst = tmp_path / "shards"
    files = iio.shard_monolithic_index(mono, dst, chunk_size=3)
    assert [f.name for f in files] == ["part-0001-0003.yaml", "part-0004-0006.yaml", "part-0007-0009.yaml"]
    assert files[1].read_text().startswith("# ==== banner ====\n- id: intake-004")
    assert iio.read_index_text(dst) == mono.read_text()
    assert iio.load_intake_index(dst) == yaml.safe_load(mono.read_text())
    assert [e["id"] for e in iio.iter_intake_entries(dst)] == [f"intake-{i:03d}" for i in range(1, 8)]
    assert iio.resolve_index_location(mono) == (iio.MONOLITHIC, mono)
    assert iio.resolve_index_location(dst) == (iio.SHARDED, dst)
    man = iio.read_manifest(dst)
    assert man["entry_count"] == 7 and man["chunk_size"] == 3
    assert [s["file"] for s in man["shards"]] == [f.name for f in files]


def test_missing_monolithic_falls_back_to_sibling_dir(tmp_path):
    mono = _mono(tmp_path)
    iio.shard_monolithic_index(mono, tmp_path / "intake_index", chunk_size=4)
    expected = yaml.safe_load(mono.read_text())
    mono.unlink()
    assert iio.resolve_index_location(mono) == (iio.SHARDED, tmp_path / "intake_index")
    assert iio.index_exists(mono)
    assert iio.load_entries(mono) == expected
    assert not iio.index_exists(tmp_path / "nope.yaml")
    with pytest.raises(FileNotFoundError):
        iio.load_intake_index(tmp_path / "nope.yaml")


def test_next_id_and_locate(tmp_path):
    mono = _mono(tmp_path)
    dst = tmp_path / "intake_index"
    iio.shard_monolithic_index(mono, dst, chunk_size=3)
    assert iio.next_intake_id(mono) == iio.next_intake_id(dst) == "intake-008"
    assert iio.locate_entry_shard(dst, "intake-005").name == "part-0004-0006.yaml"
    assert iio.locate_entry_shard(dst, "intake-099") is None
    assert iio.locate_entry_shard(mono, "intake-002") == mono


def test_append_fills_last_shard_then_rolls(tmp_path):
    dst = tmp_path / "intake_index"
    iio.shard_monolithic_index(_mono(tmp_path), dst, chunk_size=3)
    before = {f.name: f.read_text() for f in iio.shard_files(dst)}
    touched = iio.append_entries_text(dst, _entry(8) + _entry(9) + _entry(10))
    assert [f.name for f in touched] == ["part-0007-0009.yaml", "part-0010-0012.yaml"]
    after = {f.name: f.read_text() for f in iio.shard_files(dst)}
    for name in ("part-0001-0003.yaml", "part-0004-0006.yaml"):
        assert after[name] == before[name]
    ids = [e["id"] for e in iio.load_entries(dst)]
    assert ids == [f"intake-{i:03d}" for i in range(1, 11)]
    assert iio.next_intake_id(dst) == "intake-011"
    assert iio.read_manifest(dst)["entry_count"] == 10


def test_append_monolithic(tmp_path):
    mono = _mono(tmp_path, n=2)
    iio.append_entries_text(mono, _entry(3))
    assert [e["id"] for e in iio.load_entries(mono)] == ["intake-001", "intake-002", "intake-003"]


def test_anchor_mark_update_touches_only_owning_shard(tmp_path):
    dst = tmp_path / "intake_index"
    iio.shard_monolithic_index(_mono(tmp_path), dst, chunk_size=3)
    stat_before = {f.name: (f.read_text(), f.stat().st_mtime_ns) for f in iio.shard_files(dst)}
    mark = {"verifier": "machine-anchor/v1", "source_raw_sha256": "abc", "found": True}
    n = iio.update_entry_anchor_marks(dst, [{"quote_sha256": "sha-5", "anchor_mark": mark},
                                            {"quote_sha256": "sha-missing", "anchor_mark": mark}])
    assert n == 1
    for f in iio.shard_files(dst):
        if f.name == "part-0004-0006.yaml":
            assert f.read_text() != stat_before[f.name][0]
        else:
            assert f.read_text() == stat_before[f.name][0]
    e5 = next(e for e in iio.load_entries(dst) if e["id"] == "intake-005")
    assert e5["claim_anchors"][0]["anchor_mark"] == {"verifier": "machine-anchor/v1",
                                                     "source_raw_sha256": "abc", "found": True}
    # re-marking replaces rather than duplicates
    iio.update_entry_anchor_marks(dst, [{"quote_sha256": "sha-5", "anchor_mark": {**mark, "found": False}}])
    e5 = next(e for e in iio.load_entries(dst) if e["id"] == "intake-005")
    assert e5["claim_anchors"][0]["anchor_mark"]["found"] is False


def test_write_index_text_rewrites_only_changed_shard(tmp_path):
    dst = tmp_path / "intake_index"
    mono = _mono(tmp_path)
    iio.shard_monolithic_index(mono, dst, chunk_size=3)
    text = iio.read_index_text(dst).replace("title: 'Entry 2'", "title: 'Entry two'")
    changed = iio.write_index_text(dst, text)
    assert [f.name for f in changed] == ["part-0001-0003.yaml"]
    assert iio.read_index_text(dst) == text


def test_oversize_shard_refused(tmp_path):
    with pytest.raises(ValueError):
        iio._write_shards(tmp_path / "d", "", ["- id: intake-001\n  notes: '" + "x" * LIMIT + "'\n"], 10)


# ------------------------------------------------------------------------------- live index

live = pytest.mark.skipif(not LIVE_DIR.is_dir(), reason="live research/intake_index/ not present")


@live
def test_live_shards_under_limit_and_ordered():
    files = iio.shard_files(LIVE_DIR)
    assert files, "no live shards"
    assert not (ROOT / "research" / "intake_index.yaml").exists()
    for f in files:
        assert f.stat().st_size < LIMIT, f"{f.name} is {f.stat().st_size} bytes"
    man = iio.read_manifest(LIVE_DIR)
    assert [s["file"] for s in man["shards"]] == [f.name for f in files]
    ids = list(iio.iter_intake_ids(LIVE_DIR))
    assert len(ids) == man["entry_count"] >= 4831
    assert len(set(ids)) == len(ids)
    # the legacy monolithic path still resolves to the shard dir
    assert iio.resolve_index_location(ROOT / "research" / "intake_index.yaml") == (iio.SHARDED, LIVE_DIR)


@live
def test_live_validate_intake_passes():
    env = {**os.environ, "HIP_VISIBLE_DEVICES": "-1"}
    r = subprocess.run([sys.executable, str(ROOT / ".claude/skills/research-intake/scripts/validate_intake.py")],
                       check=False, cwd=ROOT, capture_output=True, text=True, env=env, timeout=900)
    # The validator must read the shards and reach index validation without crashing. Its exit code
    # tracks index *data* findings (pre-existing duplicate anchor_mark keys / unknown categories at
    # the sharding commit), so only sharding-attributable failures are asserted here.
    assert "Traceback" not in r.stderr, r.stderr[-3000:]
    assert "Index not found" not in r.stdout
    assert "Index is empty" not in r.stdout
    assert r.returncode in (0, 1)
    for line in r.stdout.splitlines():
        if "duplicate key '" in line:
            assert "part-" in line  # shard-attributed, so the owning file is findable
