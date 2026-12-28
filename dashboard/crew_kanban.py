"""Read-only crew Kanban adapter (software-factory view) for the :8100 hub.

Pure composition of feeds the hub already serves (bus roster, folded queue,
handoff board, timeline, pipeline).  No I/O, no writes: the server passes the
payloads in, this module shapes them.  Any absent or stale source degrades to
an explicit empty/stale envelope instead of raising.
"""

from __future__ import annotations

from typing import Any

COLUMNS = ("todo", "working", "ready", "shipped")
CREW_SLOTS = 16
TOKEN_QUEUE_LINK = "/bus"  # read-only view of the operator token queue

_TODO = {"PENDING", "READY", "QUEUED", "OPEN", "TODO"}
_WORKING = {"CLAIMED", "LEASED", "RUNNING", "IN_PROGRESS", "WORKING"}
_READY = {"REVIEW", "AWAITING_OPERATOR", "GATED_PASS", "VERIFIED"}
_SHIPPED = {"DONE", "SHIPPED", "CLOSED", "MERGED"}


def _src(payload: Any, name: str) -> dict:
    """Source status for one upstream payload: ok | stale | absent."""
    if not isinstance(payload, dict) or not payload or payload.get("error"):
        return {"name": name, "status": "absent"}
    fr = payload.get("_freshness")
    cls = fr.get("staleness_class") if isinstance(fr, dict) else None
    status = "stale" if cls in ("stale", "missing") else "ok"
    return {"name": name, "status": status, "as_of": (fr or {}).get("as_of")}


def _envelope(as_of: Any, sources: list[dict]) -> dict:
    bad = [s for s in sources if s["status"] != "ok"]
    return {"as_of": as_of, "stale": bool(bad),
            "source_status": {s["name"]: s["status"] for s in sources}}


def _card(row: dict) -> dict:
    tid = str(row.get("task_id") or row.get("id") or "?")
    card = {"id": tid, "title": row.get("title") or row.get("spec_ref") or tid,
            "lane": row.get("lane"), "agent": row.get("claimed_by") or row.get("agent"),
            "phase": row.get("phase"), "progress": row.get("progress"),
            "ts": row.get("ts")}
    return card


def _ready_badges(row: dict) -> dict:
    return {"tests": row.get("tests") or row.get("tests_status"),
            "diff": row.get("diff") or row.get("diff_stat"),
            "token_queue_url": TOKEN_QUEUE_LINK, "read_only": True}


def _crew(bus: dict, working_by_agent: dict) -> dict:
    roster = bus.get("agents") if isinstance(bus, dict) else None
    agents = [a for a in (roster or []) if isinstance(a, dict)]
    slots = []
    for i in range(CREW_SLOTS):
        a = agents[i] if i < len(agents) else None
        if a is None:
            slots.append({"slot": i + 1, "agent": None, "state": "empty",
                          "card_id": None, "phase": None, "progress": None})
            continue
        tid = a.get("task_id")
        work = working_by_agent.get(a.get("id")) or {}
        slots.append({"slot": i + 1, "agent": a.get("id"), "role": a.get("role"),
                      "state": "busy" if tid else "idle",
                      "heartbeat_class": a.get("heartbeat_class"),
                      "card_id": tid, "phase": work.get("phase"),
                      "progress": work.get("progress")})
    return {"slots": slots, "overflow": max(0, len(agents) - CREW_SLOTS)}


def _moved_series(timeline: dict) -> dict:
    rows = timeline.get("daily_flow") if isinstance(timeline, dict) else None
    if not isinstance(rows, list) or not rows:
        return {"available": False, "reason": "timeline daily_flow absent", "points": []}
    pts = []
    for r in rows[-14:]:
        if not isinstance(r, dict):
            continue
        pts.append({"date": r.get("date"), "agent": r.get("agent_moved"),
                    "operator": r.get("operator_moved")})
    split = any(p["agent"] is not None or p["operator"] is not None for p in pts)
    return {"available": split, "points": pts,
            "reason": None if split else "timeline carries no agent/operator trailer split yet"}


def build_payload(*, bus: dict | None, queue: dict | None, board: dict | None,
                  timeline: dict | None, pipeline: dict | None = None) -> dict:
    srcs = [_src(bus, "bus"), _src(queue, "queue"), _src(board, "board"),
            _src(timeline, "timeline"), _src(pipeline, "pipeline")]
    cols: dict[str, list[dict]] = {c: [] for c in COLUMNS}
    working_by_agent: dict[str, dict] = {}
    rows = (queue or {}).get("rows") if isinstance(queue, dict) else None
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        st = str(row.get("status") or "").upper()
        card = _card(row)
        if st in _WORKING:
            cols["working"].append(card)
            if card["agent"]:
                working_by_agent[card["agent"]] = card
        elif st in _READY:
            card["badges"] = _ready_badges(row)
            cols["ready"].append(card)
        elif st in _SHIPPED:
            cols["shipped"].append(card)
        elif st in _TODO:
            cols["todo"].append(card)
    bcols = (board or {}).get("columns") if isinstance(board, dict) else None
    for c in (bcols or {}).get("completed") or []:
        if isinstance(c, dict):
            cols["shipped"].append({"id": str(c.get("id") or "?"),
                                    "title": c.get("title"), "ts": c.get("completed")})
    as_of = {s["name"]: s.get("as_of") for s in srcs}
    col_src = {"todo": ["queue"], "working": ["queue", "bus"],
               "ready": ["queue"], "shipped": ["queue", "board"]}
    columns = {}
    for name in COLUMNS:
        used = [s for s in srcs if s["name"] in col_src[name]]
        columns[name] = {"cards": cols[name], "count": len(cols[name]),
                         "freshness": _envelope(as_of.get(used[0]["name"]), used),
                         "empty": not cols[name]}
    return {"columns": columns, "column_order": list(COLUMNS),
            "crew": _crew(bus or {}, working_by_agent),
            "agent_vs_operator_cards_moved": _moved_series(timeline or {}),
            "read_only": True, "token_queue_url": TOKEN_QUEUE_LINK,
            "_freshness": _envelope(None, srcs)}
