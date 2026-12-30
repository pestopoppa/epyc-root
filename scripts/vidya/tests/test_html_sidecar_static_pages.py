"""Wrapper classification for static project pages and interstitials."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from vidya.html_sidecar import extract_html_sidecar

_PROJECT_URL = "https://newiz430.github.io/Geometric-Decomposition/"
_RAW_ANCHOR = (
    Path("/mnt/raid0/llm/state/vidya/raw-anchors/sha256/30")
    / "3095da302ae1c39644a5688b214cbe8fced762da9233e2f76eafc2a768462c7c.raw"
)


def test_retained_intake_5123_is_substantive():
    try:
        raw = _RAW_ANCHOR.read_bytes()
    except FileNotFoundError:
        pytest.skip("Retained intake-5123 HTML is unavailable")

    result = extract_html_sidecar(raw, _PROJECT_URL, entry_id="intake-5123")

    assert result["wrapper_reason"] is None
    assert result["is_abstract_or_error_wrapper"] is False
    assert "Main results" in {heading["text"] for heading in result["headings"]}
    assert any(table["has_numeric_metrics"] for table in result["tables"])


def test_optional_figure_fallback_preserves_static_project():
    raw = b"""
    <main>
      <h1>Geometry of Latent Trajectories</h1>
      <section>
        <h2>Method</h2>
        <p>We project centered trajectories onto their principal axes and
        compare reconstruction error on a held-out dataset.</p>
        <noscript>Enable JavaScript to explore the figures.</noscript>
      </section>
      <section>
        <h2>Results</h2>
        <table>
          <tr><th>Method</th><th>Error</th></tr>
          <tr><td>Principal axes</td><td>3.2%</td></tr>
          <tr><td>Baseline</td><td>5.7%</td></tr>
        </table>
      </section>
    </main>
    """

    result = extract_html_sidecar(raw, _PROJECT_URL)

    assert result["wrapper_reason"] is None
    assert result["is_abstract_or_error_wrapper"] is False
    assert len(result["headings"]) == 3
    assert result["tables"][0]["has_numeric_metrics"]


@pytest.mark.parametrize(
    "raw",
    [
        (
            b"<title>Just a moment...</title><h1>Checking your browser</h1>"
            b"<noscript>Enable JavaScript and cookies to continue</noscript>"
        ),
        b"<div class='cf-turnstile'>Verify that you are human</div>",
        b"<noscript>JavaScript is required to continue.</noscript>",
        b"<title>Un instant...</title><script>window._cf_chl_opt = {};</script>",
    ],
    ids=["cloudflare", "turnstile", "javascript-required", "cloudflare-script"],
)
def test_challenge_wrappers(raw):
    result = extract_html_sidecar(raw, "https://example.org/project/")

    assert result["wrapper_reason"] == "challenge_wrapper"
    assert result["is_abstract_or_error_wrapper"] is True
