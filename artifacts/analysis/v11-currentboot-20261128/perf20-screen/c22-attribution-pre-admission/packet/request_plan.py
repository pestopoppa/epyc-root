"""Materialize deterministic request bodies from a previously tokenized corpus."""
import argparse
import hashlib
import json
from pathlib import Path


def token_digest(tokens):
    return hashlib.sha256(json.dumps(tokens, separators=(",", ":")).encode()).hexdigest()


def requests_for(plan, tokens):
    if not isinstance(tokens, list) or not all(type(tok) is int and tok >= 0 for tok in tokens):
        raise ValueError("tokenization must contain a nonnegative integer token list")
    suffix = plan["warm_suffix_tokens"]
    defaults = plan["request_defaults"]
    panels = []
    request_ids = set()
    for panel in plan["panels"]:
        if panel["active"] != len(panel["request_ids"]) or panel["active"] != len(panel["offsets"]):
            raise ValueError(f"{panel['id']}: inconsistent active request count")
        warm = panel["cache"] == "warm"
        count = panel["prefix_tokens"] if warm else panel["prompt_tokens"]
        requests = []
        for slot, (request_id, offset) in enumerate(zip(panel["request_ids"], panel["offsets"], strict=True)):
            if request_id in request_ids:
                raise ValueError(f"duplicate request ID {request_id!r}")
            request_ids.add(request_id)
            stop = offset + count + (suffix if warm else 0)
            if count <= 0 or offset < 0 or stop > len(tokens):
                raise ValueError(f"{panel['id']}: corpus cannot supply full token slice {offset}:{stop}")
            prompt = tokens[offset:stop]
            request = {
                "request_id": request_id,
                "slot": slot,
                "prompt_sha256": token_digest(prompt),
                "completion": {
                    **defaults, "prompt": prompt, "id_slot": slot, "cache_prompt": warm,
                    "n_predict": panel["emitted_tokens"],
                },
            }
            if warm:
                request["prime"] = {
                    **defaults, "prompt": prompt[:count], "id_slot": slot, "cache_prompt": True,
                    "n_predict": 1,
                }
            requests.append(request)
        panels.append({"id": panel["id"], "phase": panel["phase"], "requests": requests})
    return {"corpus_token_count": len(tokens), "corpus_tokens_sha256": token_digest(tokens), "panels": panels}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("tokenization", type=Path, help="saved /tokenize JSON response")
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    response = json.loads(args.tokenization.read_text(encoding="utf-8"))
    try:
        requests = requests_for(plan, response["tokens"])
    except (KeyError, TypeError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(requests, separators=(",", ":")))


if __name__ == "__main__":
    main()
