"""Full-retention discovery and strict separation from the frozen anchor extractor."""

from __future__ import annotations

import hashlib
import inspect
import importlib.util
import io
import re
import json
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from vidya import html_sidecar as sidecar  # noqa: E402
from vidya import machine_anchor  # noqa: E402


def test_frozen_extractor_invariance():
    assert machine_anchor.EXTRACTOR_ID == "vidya/machine_anchor-html-text/v1"
    assert (
        hashlib.sha256(
            inspect.getsource(machine_anchor._extract_text).encode()
        ).hexdigest()
        == "5cd54dfcdef7734dcc7d8234bd64045c0bc3fc9135bcb4ff59633f749c648332"
    )
    assert (
        machine_anchor._extractor_sha256()
        == "f2e5fa9126053893650aef5ea98dc77b76b5c1cf0eac89f8e043dd35e2661b92"
    )
    raw = b"<html><head><style>body{}</style><script>hidden</script></head><body><h1>A &amp; B</h1><p>Our <b>code</b>&nbsp; is here.</p></body></html>"
    expected = "A & B Our code is here."
    assert machine_anchor._extract_text(raw, "text/html") == expected
    sidecar.extract_html_sidecar(raw, "https://example.org")
    assert machine_anchor._extract_text(raw, "text/html") == expected


def test_full_retention_late_links():
    source = "<article><h1>Research</h1>"
    for i, fraction in enumerate((0.4023, 0.4970, 0.8665)):
        source += " " * (int(100000 * fraction) - len(source))
        source += f'<p>Our code is available at <a href="https://github.com/o/r{i}">[{"Code" if i == 0 else "here"}]</a></p>'
    source += " " * (100000 - len(source)) + "</article>"
    result = sidecar.extract_html_sidecar(
        source.encode(), "https://arxiv.org/html/2601.12345v2"
    )
    assert len(result["links"]) == 3
    assert all(link["relationship"] == "own" for link in result["links"])
    assert all(link["char_offset"] > 0.4 * len(source) for link in result["links"])
    assert result["raw_bytes"] == len(source)
    assert result["parse_complete"]
    assert result["arxiv_version"] == 2


def test_conservative_relationships_and_base():
    raw = b"""<base href="https://github.com/"><article><header><a href="authors/official">[Code]</a></header>
    <p>Our implementation: <a href="authors/new">here</a></p>
    <p>Compared with <a href="KVCC/R-KV">R-KV</a></p>
    <div class="ltx_bibliography"><li class="ltx_bibitem" id="b1"><a href="other/TriAttention">TriAttention</a></li></div>
    <p>Needle benchmark <a href="FSQ/needle">here</a></p><p><a href="someone/unrelated">here</a></p>
    <script type="application/ld+json">{"publisher":{"@type":"Organization","url":"https://magnitude.org"}}</script></article>"""
    result = sidecar.extract_html_sidecar(raw, "https://arxiv.org/html/2601.12345")
    links = result["links"]
    assert [link["relationship"] for link in links] == [
        "own",
        "own",
        "baseline",
        "baseline",
        "benchmark",
        "unknown",
        "organization",
    ]
    assert links[0]["url"] == "https://github.com/authors/official"
    assert links[3]["bib_item_id"] == "b1"
    assert links[-1]["channel"] == "json_ld"


def test_table_figure_equation_and_offsets():
    raw = """<article>é<h2 id="results">Results</h2><figure class="ltx_table" id="t1"><figcaption>Table 1: Latency</figcaption><table class="ltx_tabular"><tr><th>time</th><th>rate</th></tr><tr><td>12 µs</td><td>40 GB/s 2×</td></tr></table></figure><table class="ltx_equation ltx_align_center"><tr><td>x=1</td></tr></table><figure class="ltx_figure" id="f1"><img src="plot.png" alt="Accuracy plot"><figcaption>Results comparison</figcaption></figure><div class="ltx_equation" id="eq1">a=b</div></article>""".encode()
    result = sidecar.extract_html_sidecar(
        raw, "https://example.org/paper", source_category="paper"
    )
    assert result["raw_table_count"] == 2
    assert result["data_table_count"] == 1
    table = result["tables"][0]
    assert table["row_count"] == 2 and table["col_count"] == 2
    assert table["has_numeric_metrics"] and {"µs", "GB/s", "×"} <= set(
        table["units_seen"]
    )
    assert (
        hashlib.sha256(raw[table["byte_start"] : table["byte_end"]]).hexdigest()
        == table["sha256"]
    )
    assert result["result_figure_count"] == 1
    assert result["equations"][-1]["id"] == "eq1"
    assert result["headings"][0]["text"] == "Results"
    assert result["content_bytes"] == len(raw)


def test_wrappers_and_chrome_content():
    for url, text in [
        ("https://arxiv.org/html/2601.12345", "No HTML: LaTeXML conversion failed"),
        ("https://arxiv.org/abs/2601.12345", "Abstract"),
        ("https://example.org", "Just a moment. Enable JavaScript"),
    ]:
        result = sidecar.extract_html_sidecar(f"<p>{text}</p>".encode(), url)
        assert result["is_abstract_or_error_wrapper"] and result["wrapper_reason"]
    raw = b'<header><a href="/org">menu</a></header><nav>navigation</nav><main><article><header><a href="https://github.com/a/b">[Code]</a></header><p>Readme</p></article></main><footer>footer</footer>'
    result = sidecar.extract_html_sidecar(
        raw, "https://github.com/a/b", source_category="repo"
    )
    assert result["content_bytes"] == len(b"[Code] Readme")
    assert [link["relationship"] for link in result["links"]] == ["chrome", "own"]


@pytest.mark.parametrize(
    "url,identity,kind",
    [
        ("https://github.com/O/R.git/", "github:o/r", "github_repo"),
        (
            "https://github.com/o/r/tree/main/src/",
            "github:o/r/tree/main/src",
            "github_subpath",
        ),
        (
            "https://github.com/o/r/blob/main/f.py",
            "github:o/r/blob/main/f.py",
            "github_subpath",
        ),
        ("https://github.com/o/r/pull/12", "github:o/r/pull/12", "github_pr"),
        ("https://github.com/o/r/issues/3", "github:o/r/issues/3", "github_issue"),
        ("https://github.com/o", "github_org:o", "github_org"),
        ("https://huggingface.co/o/r", "hf:model:o/r", "hf_model"),
        ("https://huggingface.co/datasets/o/r", "hf:dataset:o/r", "hf_dataset"),
        ("https://huggingface.co/spaces/o/r", "hf:space:o/r", "hf_space"),
        (
            "https://huggingface.co/collections/o/slug",
            "hf:collection:o/slug",
            "hf_collection",
        ),
        ("https://huggingface.co/o", "hf:org:o", "hf_org"),
        ("https://arxiv.org/pdf/2601.12345v3", "arxiv:2601.12345v3", "arxiv"),
        ("https://zenodo.org/records/123", "zenodo:123", "zenodo"),
    ],
)
def test_normalize_link_identity(url, identity, kind):
    assert sidecar.normalize_link_identity(url) == (identity, kind)


def test_markdown_and_invalid_utf8(tmp_path):
    raw = (
        "# Títle\nOur code: [here](https://github.com/o/r)\nhttps://huggingface.co/datasets/o/d\nSPDX-License-Identifier: MIT\n".encode()
        + b"\xff"
    )
    result = sidecar.extract_text_sidecar(raw, "https://example.org/README.md")
    assert result["source_kind"] == "markdown"
    assert result["raw_bytes"] == len(raw)
    assert [link["channel"] for link in result["links"]] == ["markdown", "plain_url"]
    assert result["headings"][0]["text"] == "Títle"
    assert result["article"]["license_signals"][0]["channel"] == "spdx"
    assert result["links"][1]["byte_offset"] == raw.index(b"https://huggingface")
    path = sidecar.write_sidecar(
        raw,
        "https://example.org/README.md",
        "test",
        tmp_path,
        media_type="text/markdown",
    )
    assert json.loads(path.read_text())["parser_sha256"] == sidecar.parser_sha256()
    with pytest.raises(ValueError):
        sidecar.write_sidecar(raw, "https://example.org", "../escape", tmp_path)


def test_json_readme_authors_and_license():
    readme = '<p>Our code: <a href="https://github.com/o/r">here</a></p>'
    raw = (
        '<meta name="citation_author" content="Alice"><meta name="citation_title" content="Title"><script type="application/ld+json">{"author":[{"name":"Bob"}],"url":"https://example.org/project"}</script><script data-target="react-app.embeddedData">'
        + json.dumps({"payload": {"blob": {"richText": readme}}})
        + '</script><a rel="license" href="https://opensource.org/licenses/MIT">MIT license</a>'
    ).encode()
    result = sidecar.extract_html_sidecar(
        raw, "https://github.com/o/r", source_category="repo"
    )
    assert result["article"]["title"] == "Title"
    assert result["article"]["authors"] == ["Alice", "Bob"]
    assert result["article"]["license_signals"][0]["channel"] == "link"
    assert any(
        link["channel"] == "github_readme_json" and link["relationship"] == "own"
        for link in result["links"]
    )
    assert result["content_bytes"] < len(raw)


def test_pdf_full_pages(tmp_path):
    try:
        import pymupdf
    except ImportError:
        pymupdf = pytest.importorskip("fitz")
    doc = pymupdf.open()
    doc.set_metadata({"title": "PDF title", "author": "Alice; Bob"})
    for index in range(20):
        page = doc.new_page()
        page.insert_text(
            (72, 72),
            f"Page {index + 1}\n"
            + (
                "Figure 2: Accuracy results\nTable 1: Latency 5 ms\nOur code https://github.com/o/last"
                if index == 19
                else "Full retained page"
            ),
        )
        if index == 19:
            page.insert_link(
                {
                    "kind": pymupdf.LINK_URI,
                    "from": pymupdf.Rect(72, 72, 200, 90),
                    "uri": "https://huggingface.co/o/weights",
                }
            )
    raw = doc.tobytes()
    doc.close()
    result = sidecar.extract_pdf_sidecar(raw, "https://example.org/test.pdf")
    assert result["source_kind"] == "pdf" and result["media_type"] == "application/pdf"
    assert result["page_count"] == 20
    assert result["raw_sha256"] == hashlib.sha256(raw).hexdigest()
    assert result["content_bytes"] == result["extracted_text_bytes"]
    assert result["article"]["authors"] == ["Alice", "Bob"]
    assert result["article"]["title"] == "PDF title"
    assert {link["channel"] for link in result["links"]} == {"pdf_annot", "pdf_text"}
    assert result["data_table_count"] == result["result_figure_count"] == 1
    assert any(link["normalized_id"] == "github:o/last" for link in result["links"])
    assert (
        json.loads(
            sidecar.write_sidecar(
                raw, "https://example.org/test.pdf", "pdf", tmp_path
            ).read_text()
        )["page_count"]
        == 20
    )


def test_artifact_uses_store_without_fetch(monkeypatch, tmp_path):
    from vidya import raw_anchor_store

    calls = []

    def read(artifact, *, root):
        calls.append((artifact, root))
        return b"<p>Retained</p>"

    monkeypatch.setattr(raw_anchor_store, "read_raw_bytes", read)
    artifact = {"entry_url": "https://example.org", "media_type": "text/html"}
    path = sidecar.write_sidecar_from_artifact(
        artifact, "stored", tmp_path, root=tmp_path
    )
    assert calls == [(artifact, tmp_path)]
    assert json.loads(path.read_text())["extracted_text_bytes"] == len("Retained")


def test_stack_capabilities_freshness():
    inventory = yaml.safe_load(
        (
            ROOT / ".claude/skills/research-intake/references/stack_capabilities.yaml"
        ).read_text()
    )
    assert inventory["schema_version"] == 1
    assert inventory["consumer_revisions"]
    assert all(re.fullmatch(r"[0-9a-fA-F]{7,}", value)
               for value in inventory["consumer_revisions"].values())
    repos = {
        "epyc-root": ROOT,
        "epyc-orchestrator": (
            Path("/mnt/raid0/llm/views/epyc-orchestrator-main")
            if Path("/mnt/raid0/llm/views/epyc-orchestrator-main").exists()
            else Path("/mnt/raid0/llm/epyc-orchestrator")
        ),
        "epyc-inference-research": (
            Path("/mnt/raid0/llm/views/epyc-inference-research-main")
            if Path("/mnt/raid0/llm/views/epyc-inference-research-main").exists()
            else Path("/mnt/raid0/llm/epyc-inference-research")
        ),
    }
    ids = set()
    for row in inventory["capabilities"]:
        assert row["id"] not in ids
        ids.add(row["id"])
        assert set(row) >= {
            "id",
            "modality",
            "state",
            "consumer",
            "repo",
            "path",
            "symbol_or_config",
            "source_sha256",
            "check_mode",
            "evidence_path",
            "limits",
            "holds",
            "keywords",
        }
        assert row["state"] in {"supported", "experimental", "planned", "held"}
        assert not Path(row["path"]).is_absolute()
        assert re.fullmatch(r"[0-9a-fA-F]{64}", row["source_sha256"])
        assert row["check_mode"] in ("symbol", "hash")
        if repos[row["repo"]].exists():
            path = repos[row["repo"]] / row["path"]
            assert path.is_file()
            assert row["symbol_or_config"] in path.read_text("utf-8", errors="replace")
            if row["check_mode"] == "hash":
                assert hashlib.sha256(path.read_bytes()).hexdigest() == row["source_sha256"]
    assert {
        "text-serving",
        "vision-image",
        "vision-chat",
        "ocr-lighton",
        "whisper-stt",
        "voice-turn",
        "audio-bridge-m18",
        "macos-screen-voice",
        "embedding-service",
        "memory-memrl-skillbank",
        "command-prerouter",
        "cpu-gpu-hybrid",
        "epyc-cpu",
        "colab-inf89",
        "graphene-mobile-audio",
    } <= ids


@pytest.mark.parametrize(
    "filename,kind", [("ocyroe.pdf", "pdf"), ("recirc_v3.html", "html")]
)
def test_retained_smoke(filename, kind):
    path = Path("/mnt/raid0/llm/tmp/audit-20261218") / filename
    if not path.is_file():
        pytest.skip("optional retained artifact unavailable")
    if kind == "pdf":
        pytest.importorskip("fitz")
    raw = path.read_bytes()
    extractor = (
        sidecar.extract_pdf_sidecar if kind == "pdf" else sidecar.extract_html_sidecar
    )
    result = extractor(raw, "https://example.org/" + filename)
    assert result["parse_complete"] and result["source_kind"] == kind
    assert result["raw_bytes"] == len(raw)
    assert result["extracted_text_bytes"] > 0
    assert result["links"]


def test_parser_chunks_and_header_identity():
    parser = sidecar.HTMLSidecarParser()
    parser.feed("<article>é\n")
    parser.feed("<p>full text</p></article>")
    parser.close()
    assert parser.source == "<article>é\n<p>full text</p></article>"
    assert parser.nodes[1].start == len("<article>é\n")
    raw = b'<meta name="citation_title" content="NeedleMagic: Fast decoding"><article><header><a href="https://github.com/o/NeedleMagic">here</a></header><p>Benchmark compared with <a href="https://github.com/o/NeedleMagic">NeedleMagic</a></p></article>'
    result = sidecar.extract_html_sidecar(
        raw,
        "https://arxiv.org/abs/2601.12345",
        effective_url="https://arxiv.org/html/2601.12345v4",
    )
    assert [link["relationship"] for link in result["links"]] == ["own", "benchmark"]
    assert result["arxiv_version"] == 4
    assert result["version_resolution"] == "resolved"


def test_badge_licenses_overview_and_replacement_offsets():
    source = b'<article class><img alt="MIT license" src="badge.svg"><p>Licensed under Apache 2</p>\xff\n<figure><img alt="pipeline overview" src="pipeline.png"><figcaption>Pipeline overview</figcaption></figure><p>Our code <a href="https://github.com/o/r">here</a></p></article>'
    result = sidecar.extract_html_sidecar(source, "https://github.com/o/r")
    assert result["source_category"] == "repo"
    assert result["content_bytes"] < result["raw_bytes"]
    assert {s["channel"] for s in result["article"]["license_signals"]} == {
        "badge",
        "text",
    }
    assert result["result_figure_count"] == 0
    link = result["links"][0]
    decoded = source.decode("utf-8", errors="replace")
    assert link["byte_offset"] == len(decoded[: decoded.index("<a href")].encode())
    assert (
        link["context_sha256"] == hashlib.sha256(link["context"].encode()).hexdigest()
    )


def test_latexml_footer_not_flagged_as_wrapper_and_using_not_dependency():
    body = "<h2>1 Intro</h2><h2>2 Method</h2><h2>3 Experiments</h2><h2>4 Results</h2>"
    body += "<p>" + ("Empirical validation using standard data from prior runs. " * 200)
    body += ' (<a href="https://github.com/example-org/cool-method">GitHub repo</a>).</p>'
    body += "<footer>Our collaborators at LaTeXML maintain the converter.</footer>"
    res = sidecar.extract_html_sidecar(
        body.encode(),
        "https://arxiv.org/abs/2601.99999v1",
        effective_url="https://arxiv.org/html/2601.99999v1",
    )
    assert res["is_abstract_or_error_wrapper"] is False
    assert res["wrapper_reason"] is None
    gh = [lnk for lnk in res["links"] if lnk["normalized_id"] == "github:example-org/cool-method"]
    assert len(gh) == 1 and gh[0]["relationship"] in {"own", "unknown"}


@pytest.mark.parametrize("attrs", [
    'class="d-block user-select-contain" data-paste-markdown-skip',
    'class="d-block user-select-contain"',
    'data-paste-markdown-skip',
    'class="diff-table"', 'class="js-diff-table"', 'class="file-diff-split"',
])
def test_transparent_github_layout_tables(attrs):
    raw = (f'<nav>Chrome</nav><article><table {attrs}><tr><td>/bot run'
           '<markdown-accessiblity-table><table role="table"><tr><th>Latency</th></tr>'
           '<tr><td>12 ms</td></tr></table></markdown-accessiblity-table>'
           '</td></tr></table></article>').encode()
    result = sidecar.extract_html_sidecar(raw, "https://github.com/o/r/pull/12")
    assert result["raw_table_count"] == 2
    assert result["data_table_count"] == 1
    assert result["tables"][0]["headers"] == ["Latency"]
    assert "/bot run" not in result["tables"][0]["text_preview"]
    assert result["content_bytes"] == len(b"/bot run Latency 12 ms")


@pytest.mark.parametrize("reserved", [
    "blog", "docs", "posts", "tasks", "enterprise", "pricing", "join", "login", "settings",
    "new", "organizations", "models", "datasets", "spaces", "collections", "inference-endpoints",
    "inference-providers", "hardware", "learn", "chat", "support", "security", "privacy", "terms",
    "brand", "assets",
])
def test_hf_non_model_routes(reserved):
    url = f"https://huggingface.co/{reserved}/transformers"
    assert sidecar.normalize_link_identity(url) == ("url:" + url, "other")


@pytest.mark.parametrize("url,expected", [
    ("https://huggingface.co/papers/2612.26162", ("arxiv:2612.26162", "arxiv")),
    ("https://huggingface.co/papers/2612.26162v2", ("arxiv:2612.26162v2", "arxiv")),
    ("https://github.com/fluidicon.png", ("url:https://github.com/fluidicon.png", "other")),
    ("https://github.com/join", ("url:https://github.com/join", "other")),
    ("https://github.com/features/copilot", ("url:https://github.com/features/copilot", "other")),
    ("https://github.com/o/icon.svg", ("url:https://github.com/o/icon.svg", "other")),
])
def test_non_artifact_link_identities(url, expected):
    assert sidecar.normalize_link_identity(url) == expected


@pytest.mark.parametrize("extractor", [sidecar.extract_html_sidecar, sidecar.extract_text_sidecar])
def test_extra_authors_fallback(extractor):
    result = extractor(b"<p>Paper</p>", "https://example.org", extra_authors=[" Unknown ", " ", " Alice  Smith "])
    assert result["article"]["authors"] == ["Alice Smith"]
    parsed = sidecar.extract_html_sidecar(
        b'<meta name="citation_author" content="Bob">', "https://example.org", extra_authors=["Alice"])
    assert parsed["article"]["authors"] == ["Bob"]


def test_extra_authors_writers_and_pdf(tmp_path, monkeypatch):
    from vidya import raw_anchor_store
    monkeypatch.setattr(raw_anchor_store, "read_raw_bytes", lambda artifact, root: b"<p>Paper</p>")
    path = sidecar.write_sidecar_from_artifact(
        {"source_url": "https://example.org"}, "authors", tmp_path, extra_authors=["Unknown", "Alice"])
    assert json.loads(path.read_text())["article"]["authors"] == ["Alice"]
    fitz = pytest.importorskip("fitz")
    with fitz.open() as doc:
        doc.new_page().insert_text((72, 72), "Paper")
        raw = doc.tobytes()
    result = sidecar.extract_pdf_sidecar(raw, "https://example.org/p.pdf", extra_authors=["Alice"])
    assert result["article"]["authors"] == ["Alice"]
    path = sidecar.write_sidecar(raw, "https://example.org/p.pdf", "pdf-authors", tmp_path,
                                 extra_authors=["Alice"])
    assert json.loads(path.read_text())["article"]["authors"] == ["Alice"]


@pytest.fixture
def fetch_sources():
    path = ROOT / ".claude/skills/research-intake/scripts/fetch_sources.py"
    spec = importlib.util.spec_from_file_location("fetch_sources", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_arxiv_batch_metadata_offline(fetch_sources, monkeypatch):
    raw = b"""<feed xmlns="http://www.w3.org/2005/Atom">
    <entry><id>http://arxiv.org/abs/2511.08544v3</id>
    <author><name> Alice  Smith </name></author><author><name>Bob</name></author></entry>
    <entry><id>http://arxiv.org/abs/2612.26162v1</id><author><name>Carol</name></author></entry>
    <entry><id>invalid</id></entry></feed>"""
    calls = []
    def urlopen(request, timeout):
        calls.append((request, timeout))
        return io.BytesIO(raw)
    monkeypatch.setattr(fetch_sources.urllib.request, "urlopen", urlopen)
    versions, authors = fetch_sources.resolve_arxiv_metadata(["2511.08544", "2612.26162"], timeout=17)
    assert versions == {"2511.08544": 3, "2612.26162": 1}
    assert authors == {"2511.08544": ["Alice Smith", "Bob"], "2612.26162": ["Carol"]}
    assert len(calls) == 1 and calls[0][1] == 17
    assert fetch_sources.resolve_arxiv_versions(["2511.08544"]) == versions
    assert fetch_sources.resolve_arxiv_metadata([]) == ({}, {})
    monkeypatch.setattr(fetch_sources.urllib.request, "urlopen", lambda *a, **kw: io.BytesIO(b"invalid XML"))
    assert fetch_sources.resolve_arxiv_metadata(["2511.08544"]) == ({}, {})


def test_fetch_arxiv_passes_authors(fetch_sources, monkeypatch, tmp_path):
    fetcher = fetch_sources.Fetcher(tmp_path, tmp_path, 45, {"2511.08544": 3}, {"2511.08544": ["Alice"]})
    calls = []
    def write(artifact, eid, **kwargs):
        calls.append(kwargs)
        path = tmp_path / "meta.json"
        path.write_text('{"is_abstract_or_error_wrapper": false}')
        return path
    monkeypatch.setattr(fetcher, "anchored", lambda url: ("Paper", {"relative_path": "x", "effective_url": "https://arxiv.org/html/2511.08544v3"}))
    monkeypatch.setattr(fetcher, "sidecar_from_artifact", write)
    assert fetcher.fetch_arxiv({"id": "paper"}, "2511.08544")["fetch_status"] == "ok"
    assert calls[0]["extra_authors"] == ["Alice"]
    def pdf(row, url, **kwargs):
        calls.append(kwargs)
        return {}
    monkeypatch.setattr(fetcher, "anchored", lambda url: (None, None))
    monkeypatch.setattr(fetcher, "fetch_pdf", pdf)
    fetcher.fetch_arxiv({"id": "paper"}, "2511.08544")
    assert calls[-1]["extra_authors"] == ["Alice"]


def test_update_manifest_offline(fetch_sources, monkeypatch, tmp_path):
    manifest = tmp_path / "manifest.json"
    original = {"run_id": "test", "wave": 2, "stage2b_max_waves": 4, "session": {"name": "s"},
                "entries": [{"id": "inline", "url": "inline:test", "inline_text": "Hello"}]}
    manifest.write_text(json.dumps(original))
    monkeypatch.setattr(fetch_sources, "resolve_arxiv_metadata", lambda *a, **kw: ({}, {}))
    argv = ["--manifest", str(manifest), "--out-dir", str(tmp_path / "out"), "--raw-root", str(tmp_path / "raw")]
    assert fetch_sources.main(argv) == 0
    assert json.loads(manifest.read_text()) == original
    assert not (tmp_path / "manifest_input.json").exists()
    assert fetch_sources.main(argv + ["--update-manifest"]) == 0
    assert json.loads((tmp_path / "manifest_input.json").read_text()) == original
    merged = json.loads(manifest.read_text())
    for key in ("run_id", "wave", "stage2b_max_waves", "session"):
        assert merged[key] == original[key]
    resolved = json.loads((tmp_path / "out/manifest_resolved.json").read_text())
    for key in ("entries", "fetched_at", "raw_root", "arxiv_versions"):
        assert merged[key] == resolved[key]
    assert merged["entries"][0]["fetch_status"] == "inline"
    assert fetch_sources.main(argv + ["--update-manifest"]) == 0
    assert json.loads((tmp_path / "manifest_input.json").read_text()) == original
    assert not list(tmp_path.glob(".manifest-*"))


def test_hf_collection_api_offline(fetch_sources, monkeypatch, tmp_path, capsys):
    fetcher = fetch_sources.Fetcher(tmp_path, tmp_path, 17, {})
    calls = []
    def urlopen(request, timeout):
        calls.append((request, timeout))
        return io.BytesIO(b'{"items": [{"id": "a"}, {"id": "b"}]}')
    monkeypatch.setattr(fetch_sources.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(fetcher, "anchored", lambda url: (None, None))
    row = {"id": "collection", "url": "https://huggingface.co/collections/owner/slug"}
    result = fetcher.process(row)
    assert result["collection_api_status"] == "ok" and result["collection_item_count"] == 2
    assert json.loads(Path(result["collection_api_path"]).read_text())["items"] == [{"id": "a"}, {"id": "b"}]
    assert calls[0][0].full_url == "https://huggingface.co/api/collections/owner/slug"
    assert calls[0][0].get_header("User-agent") == fetch_sources.UA["User-Agent"]
    assert calls[0][1] == 17
    def fail(*a, **kw):
        raise OSError("offline")
    monkeypatch.setattr(fetch_sources.urllib.request, "urlopen", fail)
    result = fetcher.process({**row, "id": "failed"})
    assert result["collection_api_status"] == "error:offline"
    assert "WARN HF collection API" in capsys.readouterr().err
