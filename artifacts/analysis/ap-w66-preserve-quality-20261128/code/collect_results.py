"""Join terminal paired task receipts with a review sealed before unblinding."""
import argparse
import json
from pathlib import Path

from prepare import digest, json_read, json_write

HERE = Path(__file__).resolve().parent
CASE_ORDER = ("w66-repair", "pfxc-summary")
ARM_ORDER = (False, True)


def collect(blind_review):
    reviewed = json_read(blind_review) if blind_review else {}
    records = []
    stages = {}
    for case in CASE_ORDER:
        for repeat in (1, 2):
            stage = HERE / f"out/{case}-{repeat}/run"
            terminal_path = stage / "RESULT.json"
            if not terminal_path.is_file():
                continue
            terminal = json_read(terminal_path)
            stages[f"{case}-{repeat}"] = {
                "terminal_sha256": digest(terminal_path),
                "status": terminal["status"],
                "pair_receipt": terminal["pairs"][0] if len(terminal["pairs"]) == 1 else None,
                "row_wall_s": terminal.get("row_wall_s"),
            }
            for label in terminal["completed_arms"]:
                receipt = stage / f"trials/{label}/RESULT.json"
                measured = json_read(receipt)
                grade_path = stage / f"blind/{label}/grade-input.json"
                packet = json_read(grade_path)
                grades = packet["grades"]
                if case == "pfxc-summary":
                    review = reviewed.get(label)
                    if not review:
                        raise ValueError(f"Missing sealed substantive review for {label}")
                    if review["answer_sha256"] != digest(stage / f"blind/{label}/answer.md"):
                        raise ValueError(f"Substantive review does not bind answer for {label}")
                    if not isinstance(review["substantive_pass"], bool) or not review.get("reason"):
                        raise ValueError(f"Incomplete blind review for {label}")
                    grades["substantive_pass"] = review["substantive_pass"]
                    grades["substantive_reason"] = review["reason"]
                    grades["accepted"] = (measured["natural_completion"] and grades["strict_format_pass"]
                                           and grades["scoped_worker_edits"] and review["substantive_pass"])
                requests = measured["requests"]
                first = requests[0] if requests else {}
                records.append({
                    "case": case, "repeat": repeat, "id": label, "preservation": measured["preserve_thinking"],
                    "status": measured["status"], "natural_completion": measured["natural_completion"],
                    "elapsed_s": measured["elapsed_s"], "worker_s": measured["worker_s"],
                    "elapsed_start_unix": measured["elapsed_start_unix"],
                    "elapsed_end_unix": measured["elapsed_end_unix"],
                    "warm": measured["warm"], "granted_context": first.get("rendered"),
                    "first_fresh_tokens": first.get("prompt_n"), "first_cached_tokens": first.get("cache_n"),
                    "first_prefill_s": first.get("prompt_ms", 0) / 1000 if first.get("prompt_ms") is not None else None,
                    "first_ttft_s": first.get("delivered_ttft_s"), "first_wire_sha256": first.get("wire_body_sha256"),
                    "first_wire_except_preservation_sha256": first.get("normalized_body_sha256"),
                    "closed_request_count": len(requests),
                    "closed_prefill_s": sum((r.get("prompt_ms") or 0) / 1000 for r in requests),
                    "closed_decode_s": sum((r.get("predicted_ms") or 0) / 1000 for r in requests),
                    "generated_tokens": measured["observed_output_tokens"], "unknown_requests": measured["unknown_requests"],
                    "residency_samples": measured["residency_samples"], "worker_tests_exit": measured["worker_tests_exit"],
                    "terminal_reasons": packet["terminal_reasons"], "grade": grades,
                    "trial_sha256": digest(receipt), "grade_input_sha256": digest(grade_path),
                })
    ordered = sorted(records, key=lambda row: row["elapsed_start_unix"])
    for a, b in zip(ordered, ordered[1:]):
        if a["elapsed_end_unix"] > b["elapsed_start_unix"]:
            raise ValueError(f"Elapsed denominators overlap between {a['id']} and {b['id']}")
    rates = {}
    interpretable = {stage for stage, value in stages.items()
                     if value["pair_receipt"] and value["pair_receipt"]["first_request_identity_except_preservation"]}
    for preserve in ARM_ORDER:
        eligible = [row for row in records if row["preservation"] == preserve
                    and f"{row['case']}-{row['repeat']}" in interpretable]
        accepted = sum(bool(row["grade"]["accepted"]) for row in eligible)
        elapsed = sum(row["elapsed_s"] for row in eligible)
        rates["preserved" if preserve else "original"] = {
            "attempted_matched_tasks": len(eligible), "accepted_natural_tasks": accepted,
            "accepted_repairs": sum(row["case"] == "w66-repair" and row["grade"]["accepted"] for row in eligible),
            "accepted_summaries": sum(row["case"] == "pfxc-summary" and row["grade"]["accepted"] for row in eligible),
            "nonoverlapping_elapsed_s": elapsed,
            "accepted_tasks_per_elapsed_hour": accepted * 3600 / elapsed if elapsed else None,
        }
    pairs = {}
    for case in CASE_ORDER:
        normalized = {}
        for repeat in (1, 2):
            if f"{case}-{repeat}" not in interpretable:
                continue
            arms = {r["preservation"]: r for r in records if r["case"] == case and r["repeat"] == repeat}
            op, pt = (arms[arm] for arm in ARM_ORDER)
            pair = {"original_id": op["id"], "preserved_id": pt["id"],
                    "original_accepted": op["grade"]["accepted"], "preserved_accepted": pt["grade"]["accepted"],
                    "elapsed_s_saved": op["elapsed_s"] - pt["elapsed_s"]}
            for key in ("first_ttft_s", "first_prefill_s"):
                pair[f"{key}_saved"] = op[key] - pt[key] if op[key] is not None and pt[key] is not None else None
            normalized[repeat] = pair
        spreads = {}
        if len(normalized) == 2:
            for field in ("elapsed_s", "first_ttft_s", "first_prefill_s"):
                deltas = [normalized[r][f"{field}_saved"] for r in (1, 2)]
                if any(value is None for value in deltas):
                    continue
                ranges = []
                for mode in ARM_ORDER:
                    values = [row[field] for row in records if row["case"] == case and row["preservation"] == mode]
                    ranges.append(max(values) - min(values))
                spread = max(ranges)
                spreads[field] = {"same_arm_max_repeat_spread_s": spread,
                                  "both_reversals_effect_exceeds_observed_spread":
                                      deltas[0] * deltas[1] > 0 and min(map(abs, deltas)) > spread}
        pairs[case] = {"paired_repeats": normalized, "elapsed_range_warnings": spreads}
    return {"model": "Qwen3.6-35B-A3B-MTP-Q8_0", "source": "ce6fcbbde1ee58f165283fbfe74910f47bb2efba",
            "recipe": "MI210 C22, draft-MTP D2, splitting f16 KV into four 131072-token slots, scheduler 0/0",
            "freeze_sha256": digest(HERE / "SOURCE.sha256"),
            "blind_review_sha256": digest(blind_review) if blind_review else None,
            "stages": stages, "trials": records, "pairs": pairs, "rates": rates}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--blind-review", type=Path)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    json_write(args.output, collect(args.blind_review))
