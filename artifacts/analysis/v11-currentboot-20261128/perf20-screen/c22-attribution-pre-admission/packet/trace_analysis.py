"""Normalize request/trace windows and preserve execution and eligibility separately."""
import csv
import re

from screen_bounds import union_ns


SLOT_LOG = re.compile(r"^(\d+)\.(\d\d)\.(\d{3})\.(\d{3}).*?\bid\s+(\d+)\s+\| task\s+(\d+)\s+\|\s*(.*)")
PROMPT_BEGIN = re.compile(r"new prompt, n_ctx_slot = (\d+).*task.n_tokens = (\d+)")
PROMPT_END = re.compile(r"prompt eval time\s*=\s*([\d.]+) ms /\s*(\d+) tokens")
DECODE_END = re.compile(r"^eval time\s*=\s*([\d.]+) ms /\s*(\d+) tokens")
ACCEPTED = re.compile(r"accepted\s+(\d+)/(\d+) draft tokens")
BOOL_MANGLED = re.compile(r"gv_fattn_kernelI(Lb[01]E)(Lb[01]E)(Lb[01]E)(Lb[01]E)")
BOOL_DEMANGLED = re.compile(r"gv_fattn_kernel<(true|false),\s*(true|false),\s*(true|false),\s*(true|false)>")


def slot_events(lines):
    tasks = {}
    for line in lines:
        match = SLOT_LOG.match(line)
        if not match:
            continue
        minute, second, ms, us, slot, task = map(int, match.groups()[:6])
        text = match[7]
        stamp = ((minute * 60 + second) * 1_000_000 + ms * 1000 + us) * 1000
        record = tasks.setdefault((slot, task), {"draft_rounds": []})
        if m := PROMPT_BEGIN.match(text):
            record["begin"] = stamp
            record["slot_limit"], record["prompt_total"] = map(int, m.groups())
        elif m := PROMPT_END.match(text):
            record["prompt_ms"], record["prompt_n"] = float(m[1]), int(m[2])
        elif m := DECODE_END.match(text):
            record["end"] = stamp
            record["decode_ms"], record["decode_n"] = float(m[1]), int(m[2])
        elif m := ACCEPTED.match(text):
            record["draft_rounds"].append([stamp, int(m[1]), int(m[2])])
        elif "slot context shift" in text or "truncated = 1" in text:
            record["invalid"] = True
    return tasks


def align_requests(records, tasks):
    """All exact task records must admit one narrow monotonic offset bracket."""
    joined = []
    used = set()
    for request in records:
        candidates = []
        for key, task in tasks.items():
            if key in used or key[0] != request["slot"] or "begin" not in task or "end" not in task:
                continue
            matching = (
                task["prompt_total"] == request["provided_n"]
                and task.get("prompt_n") == request["timings"]["prompt_n"]
                and task.get("decode_n") == request["timings"]["predicted_n"]
                and abs(task["prompt_ms"] - request["timings"]["prompt_ms"]) <= .02
                and abs(task["decode_ms"] - request["timings"]["predicted_ms"]) <= .02
            )
            if matching:
                candidates.append((key, task))
        if len(candidates) != 1:
            raise ValueError(f"cannot uniquely join {request['request_id']} to a server task")
        key, task = candidates[0]
        if task.get("invalid") or task["slot_limit"] < request["provided_n"] + request["emitted_n"]:
            raise ValueError(f"truncated/context-shift or slot limit for {request['request_id']}")
        used.add(key)
        joined.append({**request, "server_task": key[1], "log": task})
    lower = max(item["begin_ns"] - item["log"]["begin"] for item in joined)
    upper = min(item["end_ns"] - item["log"]["end"] for item in joined)
    if not 0 <= upper - lower <= 20_000_000:
        raise ValueError(f"server/client clock bracket absent or wider than 20 ms: {[lower, upper]}")
    return joined, (lower, upper)


def dimensions(row, prefix):
    axes = tuple(int(row[f"{prefix}_{axis}"]) for axis in "XYZ")
    if min(axes) < 1:
        raise ValueError("invalid dispatch dimension")
    return axes


def csv_events(path, windows):
    """Stream raw CSV once. Keep complete dimensions and only measured intervals in memory."""
    with path.open(newline="") as stream:
        for number, row in enumerate(csv.DictReader(stream), 1):
            start, end = int(row["Start_Timestamp"]), int(row["End_Timestamp"])
            if end < start:
                raise ValueError("backwards GPU interval")
            if start == end or not any(left <= start < right or start < left < end for left, right in windows):
                continue
            grid = dimensions(row, "Grid_Size")
            workgroup = dimensions(row, "Workgroup_Size")
            if any(n % t for n, t in zip(grid, workgroup, strict=True)):
                raise ValueError("nondivisible workgroup geometry")
            yield {
                "id": number, "interval_ns": [start, end], "raw_symbol": row["Kernel_Name"],
                "queue": row["Queue_Id"], "agent": row["Agent_Id"], "correlation": row["Correlation_Id"],
                "kernel_id": row["Kernel_Id"], "grid": grid, "workgroup": workgroup,
                "groups": [n // t for n, t in zip(grid, workgroup, strict=True)],
                "private_bytes": int(row["Private_Segment_Size"]),
                "lds_bytes": int(row["Group_Segment_Size"]),
            }


def attention(event):
    name = event["raw_symbol"]
    if "gv_fattn_kernel" in name:
        match = BOOL_MANGLED.search(name) or BOOL_DEMANGLED.search(name)
        if not match:
            return "attention", "unknown", "GQA template arguments unavailable"
        q8, _, _, rows = (value in ("Lb1E", "true") for value in match.groups())
        if rows:
            return "attention", "excluded", "FAROWS row-list"
        if not q8:
            return "attention", "excluded", "F16 KV"
        if event["groups"][2] != 1:
            return "attention", "excluded", "grouped or multistream"
        return "attention", "possible", "ungrouped q8_0, width and alignment must still be proved"
    if "gv_merge_kernel" in name:
        return "attention", "unknown", "merge requires same-forward stock main join"
    if re.search(r"fattn|flash_attn|fmha", name, re.I):
        return "attention", "excluded", "separate executed attention family"
    return "other", "excluded", "non-attention dispatch"


def classify(events, phase):
    seen_gqa = {}
    previous = {}
    for event in events:
        queue = event["queue"]
        name = event["raw_symbol"]
        family, eligibility, reason = attention(event)
        groups = event["groups"]
        if family == "attention" and "gv_fattn_kernel" in name:
            seen_gqa[queue] = (event, eligibility, reason)
        if family == "attention" and "gv_merge_kernel" in name:
            prior = seen_gqa.pop(queue, None)
            # Require adjacent main/merge on the same queue with matching head and sequence geometry.
            if prior and previous.get(queue) == prior[0]["id"] and prior[0]["groups"][1:] == groups[1:]:
                main, eligibility, reason = prior
                if eligibility == "possible" and groups[1] == 4:
                    width, residue = divmod(groups[0], 6)
                    for member in (main, event):
                        member["target_shape"] = {"query_width_if_27b": width, "r": groups[0], "kv_heads": groups[1]}
                    if residue or not 1 <= width <= 16 or groups[0] > 64:
                        eligibility, reason = "excluded", "unsupported 27B width/head grouping"
                    main["rf7"], main["reason"] = eligibility, reason
        event.update(family=family, rf7=eligibility, reason=reason, kind="other")
        previous[queue] = event["id"]
    has_unpack = any("q8pc_unpack" in row["raw_symbol"] for row in events)
    has_blas = any(re.search(r"Cijk|gemm.*Tensile", row["raw_symbol"], re.I) for row in events)
    for event in events:
        name = event["raw_symbol"]
        if phase == "decode" and event["family"] == "attention" and event["rf7"] in ("possible", "unknown"):
            event["kind"] = "rf7_possible"
        elif phase == "decode" and "q8pc_mul_mat" in name:
            event["kind"] = "q8pc_decode"
        elif phase == "decode" and "q8mf6_mul_mat" in name:
            event["kind"] = "v5i_decode"
        elif phase == "prefill" and has_unpack and has_blas and (
            "q8pc_unpack" in name or ("dequant" in name and "q8_0" in name)
        ):
            event["kind"] = "prefill_conversion_possible"
            event["reason"] = "same-phase Q8 staging and BLAS observed; tensor dependency unproved"
        if event["kind"] != "other":
            event["route_receipt"] = f"kernel_trace.csv:data-row-{event['id']}"
    return events


def attention_accounting(events):
    buckets = {}
    for event in events:
        if event["family"] == "attention":
            buckets.setdefault(event["reason"], []).append(event["interval_ns"])
    intervals = [interval for group in buckets.values() for interval in group]
    return {
        "attention_summed_ns": sum(end - start for start, end in intervals),
        "attention_union_ns": union_ns(intervals),
        "attention_by_inclusion_exclusion_reason_union_ns": {key: union_ns(value) for key, value in buckets.items()},
    }
