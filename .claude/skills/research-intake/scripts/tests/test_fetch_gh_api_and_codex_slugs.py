"""Offline regression coverage for exact GitHub sources and the Stage-2 roster."""

import hashlib
import json
import stat
import subprocess
from pathlib import Path
from unittest.mock import Mock, call

import pytest

PREFIX = "https://github.com/acme/demo"
API = "repos/acme/demo"
DIFF = "diff --git a/file b/file\n-old\n+new\n"
COMMENT_OPTIONS = ("--paginate", "--slurp")
DIFF_OPTIONS = ("-H", "Accept: application/vnd.github.diff")


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    import audit_stage2_quality
    import fetch_sources

    return fetch_sources, audit_stage2_quality


@pytest.fixture
def offline_fetcher(tmp_path, monkeypatch, modules):
    fetch, _ = modules
    runner = Mock(side_effect=AssertionError("unexpected subprocess"))
    network = Mock(side_effect=AssertionError("unexpected HTTP or README fallback"))
    monkeypatch.setattr(fetch.subprocess, "run", runner)
    monkeypatch.setattr(fetch.urllib.request, "urlopen", network)
    monkeypatch.setenv("EPYC_VIDYA_RAW_ANCHOR_ROOT", str(tmp_path / "anchors"))
    instance = fetch.Fetcher(tmp_path / "out", tmp_path / "anchors", 11, {})
    return instance, runner, network


def api_call(endpoint, *options):
    return call(
        ["gh", "api", "--hostname", "github.com", "--method", "GET", *options, f"{API}/{endpoint}"],
        capture_output=True, timeout=11, check=True,
    )


@pytest.mark.parametrize(
    ("path", "requests", "expected", "category"),
    [
        (
            "releases/tag/series%2Fv2.pdf",
            [(("releases/tags/series%2Fv2.pdf",), {
                "tag_name": "series/v2.pdf", "name": "Version two", "body": "Release notes\n\nLast line.",
            })],
            ("# Version two\n\nRelease notes\n\nLast line.",),
            "repo",
        ),
        (
            "commit/abc123",
            [(("commits/abc123",), {"sha": "abc123", "commit": {"message": "Commit metadata"}}),
             (("commits/abc123", *DIFF_OPTIONS), DIFF.encode())],
            ("# Commit abc123", "Commit metadata", DIFF),
            "repo",
        ),
        (
            "issues/42#issuecomment-2",
            [(("issues/42",), {"title": "Issue title", "body": "Original issue body"}),
             (("issues/42/comments?per_page=100", *COMMENT_OPTIONS), [
                 [{"user": {"login": "first"}, "html_url": f"{PREFIX}/issues/42#issuecomment-1",
                   "body": "First page comment"}],
                 [{"user": {"login": "second"}, "html_url": f"{PREFIX}/issues/42#issuecomment-2",
                   "body": "Second page comment"}],
             ])],
            ("Original issue body", "First page comment", "Second page comment"),
            "issue",
        ),
        (
            "tree/feature%2Fbranch/src/hello%20world",
            [(("contents/src/hello%20world?ref=feature%2Fbranch",), [
                {"type": "file", "path": "src/hello world/main.py", "sha": "a1"},
                {"type": "dir", "path": "src/hello world/internal", "sha": "b2"},
            ])],
            ("# Directory src/hello world at feature/branch", "file src/hello world/main.py (a1)",
             "dir src/hello world/internal (b2)"),
            "repo",
        ),
    ],
)
def test_exact_github_source(offline_fetcher, modules, path, requests, expected, category):
    fetcher, runner, network = offline_fetcher
    _, audit = modules
    runner.side_effect = [
        subprocess.CompletedProcess("gh", 0, stdout=data if isinstance(data, bytes) else json.dumps(data).encode())
        for _, data in requests
    ]
    url = f"{PREFIX}/{path}"
    row = fetcher.process({"id": "source", "url": url})

    assert row["fetch_status"] == "ok", row
    assert row["anchored"] is True
    assert row["effective_url"] == url
    assert runner.call_args_list == [api_call(*args) for args, _ in requests]
    network.assert_not_called()
    anchor_path = Path(row["raw_path"])
    raw = anchor_path.read_bytes()
    assert stat.S_IMODE(anchor_path.stat().st_mode) == 0o600
    assert Path(row["text_path"]).read_bytes() == raw
    assert all(fragment in raw.decode() for fragment in expected)
    artifact = row["source_artifact"]
    assert fetcher.store.read_raw_bytes(artifact) == raw
    quote = expected[0].splitlines()[0]
    anchor = {"source_artifact": artifact, "source_revision": url, "quote": quote,
              "quote_sha256": hashlib.sha256(fetcher.ma.normalized_quote(quote).encode()).hexdigest()}
    assert fetcher.ma.verify_source_anchor(anchor, entry_url=url) == (True, "verified")

    meta = json.loads(Path(row["meta_path"]).read_text())
    assert audit._meta_schema_errors(meta) == []
    assert (meta["entry_id"], meta["source_kind"], meta["source_category"]) == ("source", "text", category)
    assert meta["effective_url"] == meta["source_url"] == url
    assert meta["media_type"] == "text/plain"
    assert meta["parse_complete"] is True
    assert meta["version_resolution"] == "not_applicable"
    assert meta["content_bytes"] == len(raw)
    assert meta["raw_sha256"] == row["raw_sha256"] == hashlib.sha256(raw).hexdigest()


def test_api_failure_does_not_fall_back(offline_fetcher):
    fetcher, runner, network = offline_fetcher
    runner.side_effect = subprocess.CalledProcessError(1, ["gh", "api"])
    row = fetcher.process({"id": "missing", "url": f"{PREFIX}/issues/404"})
    assert row["fetch_status"] == "error"
    assert "meta_path" not in row
    assert runner.call_args_list == [api_call("issues/404")]
    network.assert_not_called()


@pytest.mark.parametrize(
    ("path", "primary", "category"),
    [
        ("", "https://raw.githubusercontent.com/acme/demo/HEAD/README.md", "repo"),
        ("/blob/main/src/main.py", "https://raw.githubusercontent.com/acme/demo/main/src/main.py", "repo"),
        ("/pull/7/files", f"{PREFIX}/pull/7", "pr"),
    ],
)
def test_existing_github_routes(offline_fetcher, modules, monkeypatch, path, primary, category):
    fetcher, runner, network = offline_fetcher
    fetch, _ = modules
    raw = b"Existing source content"
    artifact = fetcher.store.store_raw_bytes(raw, {
        "entry_url": primary, "requested_url": primary, "effective_url": primary,
        "retrieved_at_utc": "2027-01-01T00:00:00Z", "media_type": "text/plain",
        "extractor_id": fetcher.ma.EXTRACTOR_ID, "extractor_sha256": fetcher.ma._extractor_sha256(),
    }, root=fetcher.raw_root)
    anchored = Mock(side_effect=lambda url: (raw.decode(), artifact) if url == primary else (None, None))
    monkeypatch.setattr(fetcher, "anchored", anchored)
    get = Mock(return_value=DIFF.encode())
    monkeypatch.setattr(fetch, "_get", get)

    row = fetcher.process({"id": "existing", "url": PREFIX + path})
    assert row["fetch_status"] == "ok", row
    assert row["source_artifact"] == artifact
    assert Path(row["text_path"]).read_bytes() == raw
    assert json.loads(Path(row["meta_path"]).read_text())["source_category"] == category
    assert anchored.call_args_list[0] == call(primary)
    if category == "pr":
        get.assert_called_once_with(f"{PREFIX}/pull/7.diff", 11)
        assert Path(row["extras"][0]["path"]).read_text() == DIFF
    else:
        get.assert_not_called()
    runner.assert_not_called()
    network.assert_not_called()


def test_large_directory_uses_complete_git_tree(offline_fetcher):
    fetcher, runner, network = offline_fetcher
    payloads = [
        [{}] * 1000,
        {"commit": {"tree": {"sha": "root"}}},
        {"tree": [{"type": "tree", "path": "src", "sha": "child"}]},
        {"tree": [{"type": "blob", "path": "last.py", "sha": "last"}], "truncated": False},
    ]
    runner.side_effect = [subprocess.CompletedProcess("gh", 0, stdout=json.dumps(data).encode())
                          for data in payloads]
    row = fetcher.process({"id": "large", "url": f"{PREFIX}/tree/main/src"})
    assert row["fetch_status"] == "ok", row
    assert "blob src/last.py (last)" in Path(row["text_path"]).read_text()
    assert runner.call_args_list == [
        api_call("contents/src?ref=main"), api_call("commits/main"),
        api_call("git/trees/root"), api_call("git/trees/child"),
    ]
    network.assert_not_called()


@pytest.mark.parametrize(
    ("model", "allowed"),
    [
        ("gpt-6.1-sol", True), ("gpt-6.2-sol", True), ("gpt-6.3-astra", True),
        ("opus", True), ("claude-opus-5-5", True),
        ("gpt-6.3-astra-fake", False), ("gpt-6.2-sol-mini", False),
        ("gpt-6.2-terra", False), ("sonnet", False), ("unknown", False),
    ],
)
def test_dispatch_model_allowlist(modules, model, allowed):
    _, audit = modules
    record = {
        "worker_id": "w1", "requested_model": model, "resolved_model": model,
        "requested_effort": "high", "resolved_effort": "high", "max_turns": 70,
        "exit_code": 0, "finished_at": "2027-01-01T00:00:00Z",
    }
    findings = audit.check_worker_contract(record, [], phase="post")
    assert [finding.rule_id for finding in findings] == ([] if allowed else ["MODEL_DISALLOWED"] * 2)
