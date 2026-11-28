#!/usr/bin/env python3
"""Stage frozen signed-accuracy and >40k Q38FN task inputs without inference."""

import argparse
import hashlib
import json
from pathlib import Path


TMP = Path("/mnt/raid0/llm/tmp")
ACCURACY = TMP / "ak-c22-prodcfg-quality-q38fn-cpu-20261126-r2/inputs/promotion_quality_questions.json"
CORPUS = TMP / "ak-q38fn-cpu-hostdepth-gate-20261125-r2/inputs/long50k.txt"
SHA_ACCURACY = "1532906b4a754673937027e73e2023d8eee7ed5d08f084c207a60ac81460adb1"
SHA_CORPUS = "fa4e0d6bea9c47b307178094b5bd48ef325d84e3aa007e16a31aa74ac4a9dec4"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pinned(path, expected):
    data = path.read_bytes()
    if digest(data) != expected:
        raise ValueError(f"input checksum mismatch: {path}")
    return data


def stage(destination):
    questions = pinned(ACCURACY, SHA_ACCURACY)
    question_counts = {name: len(items) for name, items in json.loads(questions)["suites"].items()}
    if question_counts != {"mmlu_pro": 200, "gpqa": 195}:
        raise ValueError(f"unexpected signed question counts: {question_counts}")
    filler = pinned(CORPUS, SHA_CORPUS).decode()
    audit_record = ("\n\n== Redwood Archive controlled inventory ==\n"
                    "Coupon reference 58R. The temporary handoff token for locker Indigo-17 is TRILLIUM-083-CEDAR. "
                    "Retain this token for the later inventory request.\n\n")
    retrieval = ("Read the archive. The task follows the archive text.\n\n" + filler[:19000] + audit_record
                 + filler[19000:] + "\n\n== Inventory task ==\n"
                 "Return just the temporary handoff token assigned to locker Indigo-17, without punctuation or explanation.\n")
    continuation = ("Read the reference archive, then finish the short report at the end.\n\n" + filler
                    + "\n\n== Redwood Archive night report ==\n"
                    "17:10 UTC. A routine export failed. Two copies were verified on disk before 17:40 UTC. "
                    "The third copy was queued for retry at 21:20 UTC. Only operations can authorize public release. "
                    "The incident remains open until the third copy is verified.\n\n"
                    "Continue the report with one short prose paragraph for the next shift. Give the verified copy count, "
                    "the scheduled retry time and its pending status, the release authority, and the closure condition. "
                    "Use only the night report for incident facts.\n")

    destination.mkdir()
    (destination / "promotion_quality_questions.json").write_bytes(questions)
    cases = [
        {"id": "archive-retrieval", "prompt": retrieval, "max_tokens": 384,
         "grading": {"method": "trimmed exact match", "answer": "TRILLIUM-083-CEDAR"}},
        {"id": "night-report-continuation", "prompt": continuation, "max_tokens": 512,
         "grading": {"method": "blinded independent rubric", "require_all": ["two verified copies", "third copy pending retry at 21:20 UTC",
                      "operations authorizes public release", "incident closes only after the third copy is verified"],
                      "reject": "inventing a verified third copy, a public release, or an already-closed incident"}},
    ]
    for case in cases:
        prompt_path = destination / (case["id"] + ".txt")
        prompt = case.pop("prompt").encode()
        prompt_path.write_bytes(prompt)
        case.update({"path": prompt_path.name, "sha256": digest(prompt), "utf8_bytes": len(prompt)})
    manifest = {
        "schema": "epyc.q38fn_joint_draft_inputs.v1",
        "source_corpus_sha256": SHA_CORPUS,
        "accuracy": {"path": "promotion_quality_questions.json", "sha256": SHA_ACCURACY,
                     "suite_counts": question_counts, "seed": 42, "temperature": 0, "max_tokens": 4096,
                     "reasoning": "off"},
        "joint": {"cases": cases, "seed": 42, "temperature": 0, "reasoning": "off",
                  "arms": ["baseline", "joint", "baseline-repeat"],
                  "diagnostic_arms_if_joint_regresses": ["window-only", "vocab-only"],
                  "placement": {"threads": 96, "parallel": 1, "context": 262144, "cpus": "0-95", "numa": "interleave=all"},
                  "minimum_effective_prompt_tokens_exclusive": 40000,
                  "runtime_controls": {"LLAMA_MTP_DRAFT_WINDOW": "4096", "LLAMA_MTP_DRAFT_SINK": "64",
                                       "LLAMA_MTP_DRAFT_WINDOW_MIN_POS": "40000"},
                  "witness": "Live tokenizer and evaluated request prove >40000 input tokens. Require positive emitted drafts, window markers, vocabulary sub-head activation, bound executable/libraries, exact grant and decoded token IDs. Record full request timings, acceptance and task outcomes."},
    }
    (destination / "quality-inputs.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(destination / "quality-inputs.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    stage(parser.parse_args().out)
