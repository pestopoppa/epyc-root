"""Tests for the frozen HS-19d.P0 gate and plan seed corpus."""

import copy
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "artifacts/hs19d-preflight/gate_plan_seed_corpus.v1.json"
SPEC = importlib.util.spec_from_file_location(
    "validate_hs19d_p0_corpus", ROOT / "scripts/harness/validate_hs19d_p0_corpus.py"
)
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


@pytest.fixture
def corpus():
    return json.loads(CORPUS.read_text(encoding="utf-8"))


def _case(corpus, gate):
    return next(c for c in corpus["cases"] if c["expected_gate"] == gate)


def _rehash(corpus):
    corpus["corpus_sha256"] = validator.corpus_digest(corpus["cases"])


def test_committed_corpus_is_valid(corpus):
    assert validator.validate_corpus(corpus) == []
    assert validator.main([str(CORPUS)]) == 0


def test_seed_cases_match_source_document(corpus):
    doc = (ROOT / "docs/design/hs19d-p0-seed-corpus-20261102.md").read_text(encoding="utf-8")
    seeds = [c for c in corpus["cases"] if c["id"] in validator.SEED_IDS]
    assert len(seeds) == 6
    for case in seeds:
        assert f"**Request:** “{case['prompt']}”" in doc
        assert case["rationale"] in doc
        assert case["source"]["verbatim_block"] in doc
        assert f"**Proposed label:** `{case['source_label']}`" in case["source"]["verbatim_block"]


def test_tampered_hash_fails(corpus):
    corpus["cases"][0]["prompt"] += " tampered"
    assert any("corpus_sha256" in e for e in validator.validate_corpus(corpus))


# Each mutation is re-hashed so that the targeted rule, not the digest, must reject it.
@pytest.mark.parametrize(
    "mutate, expected",
    [
        (lambda c: c["cases"].append(copy.deepcopy(c["cases"][0])), "duplicate case id"),
        (lambda c: _case(c, "decompose").update(expected_plan_steps=[]), "decompose needs"),
        (
            lambda c: _case(c, "single").update(
                expected_plan_steps=_case(c, "decompose")["expected_plan_steps"]
            ),
            "empty expected_plan_steps",
        ),
        (lambda c: c["cases"][0].pop("provenance"), "provenance"),
        (lambda c: c["cases"][0].pop("review_status"), "review_status"),
        (lambda c: c["cases"][0].update(expected_gate="scout"), "invalid expected_gate"),
        (lambda c: c["cases"][0].update(rationale=" "), "empty rationale"),
        (
            lambda c: _case(c, "decompose")["expected_plan_steps"][0].update(depends_on=["S9"]),
            "depends_on",
        ),
        (lambda c: c.update(cases=c["cases"][:6]), "at least"),
        (lambda c: c.update(schema_version="v0"), "schema_version"),
    ],
)
def test_negative_controls_fail_closed(corpus, mutate, expected, tmp_path):
    mutate(corpus)
    _rehash(corpus)
    errors = validator.validate_corpus(corpus)
    assert any(expected in e for e in errors), errors
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps(corpus), encoding="utf-8")
    assert validator.main([str(bad)]) == 1
