#!/usr/bin/env python3
"""Freeze disjoint WikiText source articles and exact model-specific token IDs."""
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys

D = Path(__file__).parent
SOURCE = Path("/mnt/raid0/llm/data/wiki.test.raw")
STORE = Path("/mnt/raid0/llm/kernels/builds/cpu-20261126-ce6fcbbde-c22-composite/bin")
LLAMA = Path("/mnt/raid0/llm/llama-worktrees/c22-n10-20261128")
MODELS = {
    "A3B": Path("/mnt/raid0/llm/models/Qwen3.6-35B-A3B-MTP-Q8_0.gguf"),
    "Q38FN": Path("/mnt/raid0/llm/models/unsloth/Qwen3.8-Flash-Next-GGUF/UD-IQ4_XS/Qwen3.8-Flash-Next-UD-IQ4_XS-00001-of-00003.gguf"),
}
PARTITION = 24
WIDTH = 512
LEGACY_EXCLUSION = 8
TITLE = re.compile(r"^[ \t]*= ([^=\n].*?) =[ \t]*$", re.M)

sys.path.insert(0, str(LLAMA / "gguf-py"))
from gguf import GGUFReader

def hash_bytes(data):
    return hashlib.sha256(data).hexdigest()

def tokenizer(path):
    reader = GGUFReader(path)
    fields = {key: field for key, field in reader.fields.items() if key.startswith("tokenizer.")}
    digest = hashlib.sha256()
    for key, field in sorted(fields.items()):
        digest.update(key.encode() + b"\x00")
        digest.update(bytes(field.types))
        digest.update(struct.pack("<Q", len(field.data)))
        for index in field.data:
            part = field.parts[index].tobytes()
            digest.update(struct.pack("<Q", len(part)))
            digest.update(part)
    if "tokenizer.ggml.tokens" not in fields:
        raise ValueError(f"missing tokenizer token table in {path}")
    return {"sha256": digest.hexdigest(), "vocab": len(fields["tokenizer.ggml.tokens"].data),
            "field_count": len(fields), "path": str(path)}

def main():
    data = SOURCE.read_bytes()
    content = data.decode("utf-8")
    article_dir = D / "inputs" / "articles"
    article_dir.mkdir(parents=True, exist_ok=True)
    headings = list(TITLE.finditer(content))
    articles = []
    for i, heading in enumerate(headings):
        text = content[heading.start():headings[i+1].start() if i+1 < len(headings) else len(content)]
        payload = text.encode()
        title = heading[1]
        uuid = hash_bytes((title.casefold() + "\0" + text).encode())
        target = article_dir / f"{i:02d}.txt"
        target.write_bytes(payload)
        articles.append({"ordinal": i, "title": title, "cluster": uuid, "path": str(target),
                         "article_sha256": hash_bytes(payload)})
    env = {**os.environ, "LD_LIBRARY_PATH": str(STORE), "HIP_VISIBLE_DEVICES": "-1", "OMP_NUM_THREADS": "1"}
    model_inputs = {}
    for model, path in MODELS.items():
        result = subprocess.run([str(D / "capture"), "tokenize", str(path), *(a["path"] for a in articles)],
                                env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True, text=True)
        (D / f"tokenize-{model}.log").write_text(result.stderr)
        tokens = [[int(item) for item in line.split(",")] if line else [] for line in result.stdout.splitlines()]
        if len(tokens) != len(articles):
            raise ValueError(f"tokenizer returned {len(tokens)} token rows for {len(articles)} articles")
        model_inputs[model] = {"tokenizer": tokenizer(path), "tokens": tokens}
    eligible = [row for row in articles if row["ordinal"] >= LEGACY_EXCLUSION
                and all(len(model["tokens"][row["ordinal"]]) == WIDTH for model in model_inputs.values())]
    eligible.sort(key=lambda row: row["cluster"])
    if len(eligible) < 2 * PARTITION:
        raise ValueError(f"only {len(eligible)} articles have {WIDTH} tokens in both vocabularies")
    manifest = {
        "schema": "epyc.n10.article-inputs.v1", "source": str(SOURCE), "source_sha256": hash_bytes(data),
        "source_article_count": len(articles), "eligible_article_count": len(eligible),
        "legacy_excluded": articles[:LEGACY_EXCLUSION], "selection": "first 48 eligible by source cluster SHA, alternating analysis and qualification",
        "context": WIDTH, "basis": "one distinct top-level source article per context",
        "partitions": {},
    }
    for i, part in enumerate(("analysis", "qualification")):
        sources = eligible[i:2 * PARTITION:2]
        manifest["partitions"][part] = {"sources": sources, "models": {}}
        for model, data in model_inputs.items():
            vocab = data["tokenizer"]["vocab"]
            chunks = [data["tokens"][row["ordinal"]] for row in sources]
            if any(token < 0 or token >= vocab for chunk in chunks for token in chunk):
                raise ValueError(f"bad {model} token IDs")
            payload = b"".join(struct.pack("<" + "i" * WIDTH, *chunk) for chunk in chunks)
            target = D / f"inputs/{part}-{model}.ids"
            target.write_bytes(payload)
            manifest["partitions"][part]["models"][model] = {
                "path": str(target), "tokens_sha256": hash_bytes(payload), "tokenizer": data["tokenizer"],
                "sequence_tokens_sha256": [hash_bytes(payload[i:i+WIDTH*4])
                                           for i in range(0, len(payload), WIDTH*4)],
            }
    freeze = D / "inputs/FROZEN.json"
    freeze.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"{len(articles)} articles, {len(eligible)} eligible; 24 analysis and 24 distinct qualification")
    print(f"{freeze.name} sha256={hash_bytes(freeze.read_bytes())}")

if __name__ == "__main__":
    main()
