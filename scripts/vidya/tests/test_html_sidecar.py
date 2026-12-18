"""Full-retention discovery and strict separation from the frozen anchor extractor."""

from __future__ import annotations

import hashlib
import inspect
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
    assert inventory["checked_at"] == "2026-12-18T16:10:00Z"
    assert all(len(value) == 7 for value in inventory["consumer_revisions"].values())
    repos = {
        "epyc-root": ROOT,
        "epyc-orchestrator": (
            Path("/mnt/raid0/llm/views/epyc-orchestrator-main")
            if Path("/mnt/raid0/llm/views/epyc-orchestrator-main").exists()
            else Path("/mnt/raid0/llm/epyc-orchestrator")
        ),
        "epyc-inference-research": Path("/mnt/raid0/llm/epyc-inference-research"),
    }
    ids = set()
    for row in inventory["capabilities"]:
        assert row["id"] not in ids
        ids.add(row["id"])
        assert set(row) == {
            "id",
            "modality",
            "state",
            "consumer",
            "repo",
            "path",
            "symbol_or_config",
            "source_sha256",
            "evidence_path",
            "limits",
            "holds",
            "keywords",
        }
        assert row["state"] in {"supported", "experimental", "planned", "held"}
        assert not Path(row["path"]).is_absolute()
        path = repos[row["repo"]] / row["path"]
        assert path.is_file()
        assert hashlib.sha256(path.read_bytes()).hexdigest() == row["source_sha256"]
        assert row["symbol_or_config"] in path.read_text()
        assert (repos[row["repo"]] / row["evidence_path"]).is_file()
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
