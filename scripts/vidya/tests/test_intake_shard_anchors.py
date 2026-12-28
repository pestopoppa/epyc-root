"""Regression coverage for independent YAML anchor namespaces in intake shards."""

from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "vidya"))
import sync as vsync

iio = vsync.iio


def test_no_alias_dumper_expands_shared_lists_and_dicts():
    shared = {"paths": ["handoffs/example.md"]}
    entries = [{"refs": shared}, {"refs": shared, "paths": shared["paths"]}]
    dumped = yaml.dump(entries, Dumper=iio.NoAliasSafeDumper)
    assert not list(iio._yaml_references(dumped))
    assert yaml.safe_load(dumped) == entries


@pytest.mark.parametrize("reference", ["&named [item]", "*named"])
def test_text_writers_refuse_yaml_references(tmp_path, reference):
    shards = tmp_path / "intake_index"
    shards.mkdir()
    part = shards / "part-0001-0500.yaml"
    original = "- id: intake-001\n  title: 'literal &named and *named'\n"
    part.write_text(original, encoding="utf-8")
    iio.write_manifest(shards)
    index = tmp_path / "source.yaml"
    entry = f"- id: intake-002\n  refs: {reference}\n"
    index.write_text(entry, encoding="utf-8")
    original_manifest = (shards / iio.MANIFEST_NAME).read_bytes()

    with pytest.raises(ValueError, match="YAML anchors and aliases"):
        iio.append_entries_text(shards, entry)
    with pytest.raises(ValueError, match="YAML anchors and aliases"):
        iio.write_index_text(shards, original + entry)
    with pytest.raises(ValueError, match="YAML anchors and aliases"):
        iio.shard_monolithic_index(index, shards)
    assert part.read_text(encoding="utf-8") == original
    assert (shards / iio.MANIFEST_NAME).read_bytes() == original_manifest

    iio.append_entries_text(shards, "- id: intake-003\n  title: 'literal &named and *named'\n")
    assert iio.load_entries(shards)[-1]["title"] == "literal &named and *named"


@pytest.mark.parametrize("merged", [True, False], ids=["git-ref", "worktree"])
@pytest.mark.parametrize("anchors", ["reused", "unique", "none"])
def test_sync_ingests_two_shards(tmp_path, monkeypatch, merged, anchors):
    shard_rel = vsync.INDEX_REL.removesuffix(".yaml")
    shards = tmp_path / shard_rel
    shards.mkdir(parents=True)
    blobs = {}
    for n in (1, 2):
        name = f"part-{n:04d}-{n:04d}.yaml"
        claims = f"[This is synthetic claim {n}.]"
        anchor_name = "id001" if anchors == "reused" else f"local_{n}"
        anchor, copy = (f"&{anchor_name} ", f"*{anchor_name}") if anchors != "none" else ("", claims)
        blobs[name] = (
            f"- id: intake-{n:03d}\n"
            "  title: 'Café &id001 and *id001'\n"
            f"  url: https://example.invalid/{n}\n"
            "  ingested_date: '2026-12-28'\n"
            f"  key_claims: {anchor}{claims}\n"
            f"  copy: {copy}\n"
        ).encode()
        (shards / name).write_bytes(blobs[name])

    def git_read(args, **kwargs):
        if args == ["git", "ls-tree", "--name-only", f"origin/main:{shard_rel}"]:
            return subprocess.CompletedProcess(args, 0, "\n".join(reversed(blobs)))
        if args == ["git", "show", f"origin/main:{vsync.CC_REGISTER_REL}"]:
            return subprocess.CompletedProcess(args, 1, b"", b"not present")
        git, verb, blob = args
        prefix, name = blob.rsplit("/", 1)
        assert (git, verb, prefix) == ("git", "show", f"origin/main:{shard_rel}")
        return subprocess.CompletedProcess(args, 0, blobs[name])

    if merged:
        monkeypatch.setattr(subprocess, "run", git_read)
    index_path = None if merged else shards
    ledger_path = tmp_path / "ledger.jsonl"
    data, _ = vsync.load_index(index_path, fetch=False)
    assert yaml.safe_load(data) == iio.load_entries(shards)
    report = vsync.sync(ledger_path, index_path, as_of="2026-12-28T00:00:00Z", fetch=False)
    assert report["entries_read"] == 2
    assert report["frames_emitted"] > 0
    assert report["intake_fresh"]
    if anchors != "reused":
        raw = b"".join(blobs.values())
        assert data == raw
        assert report["index_sha256"] == hashlib.sha256(raw).hexdigest()


def test_repository_shards_have_no_generated_anchors_and_concatenate_cleanly():
    for part in iio.index_files():
        references = iio._yaml_references(part.read_text(encoding="utf-8"))
        assert not any(token.value.startswith("id") for token in references), part
    entries = yaml.load(iio.read_index_bytes(), Loader=iio._LOADER)
    assert entries == iio.load_entries()
    assert len(entries) == iio.read_manifest(iio.DEFAULT_INDEX.with_suffix(""))["entry_count"]
