#!/usr/bin/env python3
"""owner_watch.py - owner-watcher liveness (AK row-robustness RCA 2026-11-24 item 6b / F10).

The row-owner-loop watcher (`watch_rows.sh`) is a `while true` loop with no heartbeat; when it died nobody noticed and the
smoke-fail inbox went undrained for hours. watch_rows.sh now touches <flags>/state/owner-watch/<owner>.hb every loop; the
keeper calls check() each tick:

    owner has live rows (ready/ manifests) AND <owner>.hb older than STALE_S  -> OWNER-WATCHER-DEAD <owner>, once per change
                                                                                 (re-armed when the heartbeat is fresh again)
    owner has live rows and NO <owner>.hb (never ran the watcher)            -> one INFO log line, no alert

State: <flags>/state/owner-watch/.alerted.json. Never raises into the keeper (the caller wraps it too).

Also provides stale_row_sweep() (PM-STALE-ROW-SWEEP): flags rows that have been `stopped` or `smoke-queued`
for more than STALE_ROW_S (6 h) with an explicit owner alert via notify.emit."""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
import time

STALE_S = 600
STALE_ROW_S = 6 * 3600


def hb_dir(flags):
    return os.path.join(flags, "state", "owner-watch")


def _state_path(flags):
    return os.path.join(hb_dir(flags), ".alerted.json")


def _load(p):
    try:
        with open(p) as f:
            v = json.load(f)
        return v if isinstance(v, dict) else {}
    except (OSError, ValueError):
        return {}


def _save(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w") as f:
        json.dump(d, f, indent=1, sort_keys=True)
    os.replace(tmp, p)


def _iso_epoch(val):
    if not isinstance(val, str) or not val.strip():
        return None
    try:
        return dt.datetime.fromisoformat(val.strip()).timestamp()
    except ValueError:
        return None


def _pid_alive(pid):
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return False
    try:
        with open(f"/proc/{pid}/stat") as f:
            st = f.read().rsplit(")", 1)[1].split()[0]
        return st != "Z"
    except OSError:
        return False


def _is_terminal_or_withdrawn(flags, rid):
    dd = os.path.join(flags, "dryrun", rid)
    return any(os.path.exists(p) for p in (
        os.path.join(flags, "grants", rid + ".complete"),
        os.path.join(flags, "filing-done", rid + ".FILED"),
        os.path.join(dd, ".withdrawn"),
        os.path.join(dd, ".superseded"),
        os.path.join(flags, "withdrawn", rid + ".json"),
        os.path.join(flags, "ready", ".withdrawn", rid + ".json"),
        os.path.join(flags, "ready", ".withdrawn", rid + ".pending.json"),
        os.path.join(flags, "ready", ".superseded", rid + ".json"),
    ))


def _resolve_stop_path(d, rf_mod=None):
    if rf_mod is not None and hasattr(rf_mod, "resolve_stop_path"):
        try:
            return rf_mod.resolve_stop_path(d)
        except Exception as e:  # noqa: BLE001 - fall back to the literal stop_file
            print(f"STALE-ROW resolve_stop_path failed: {type(e).__name__}: {e}", file=sys.stderr)
    sf = str((d or {}).get("stop_file") or "")
    if sf.startswith("/") and "$" not in sf and "`" not in sf:
        return os.path.normpath(sf)
    return None


def _ended_stopped_info(ended_path):
    try:
        with open(ended_path, errors="replace") as f:
            lines = f.read(4096).splitlines()
    except OSError:
        return None
    if not lines:
        return None
    first = lines[0].strip()
    if not (re.search(r"(^|\s)rc=75(\s|$)", first) and re.search(r"(^|\s)reason=(partial-\S*)?stopped(\s|$)", first)):
        return None
    t_match = re.search(r"(?:^|\s)time=(\S+)", first)
    at = _iso_epoch(t_match.group(1)) if t_match else None
    if at is None:
        try:
            at = os.path.getmtime(ended_path)
        except OSError:
            return None
    owner = None
    for ln in lines[1:]:
        if ln.startswith("owner="):
            owner = ln.split("=", 1)[1].strip() or None
            break
    return at, owner


def _already_alerted(notify_mod, flags, kind, rid, disc):
    try:
        if notify_mod is not None and hasattr(notify_mod, "_marker") and hasattr(notify_mod, "event_key"):
            return os.path.exists(notify_mod._marker(flags, notify_mod.event_key(kind, rid, disc)))
    except Exception as e:  # noqa: BLE001 - emit() itself is idempotent
        print(f"STALE-ROW marker check failed: {type(e).__name__}: {e}", file=sys.stderr)
    return False


def _sha256_file(path):
    try:
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except OSError:
        return None


def stale_row_sweep(flags, allrows=None, now=None, threshold_s=STALE_ROW_S, notify_mod=None, log=print, emit=None, rf_mod=None):
    """Flag rows that have been `stopped` or `smoke-queued` for > threshold_s (default 6 h) to their owners."""
    now = time.time() if now is None else float(now)
    threshold_s = float(threshold_s)
    if rf_mod is None:
        try:
            import rowflow as rf_mod
        except ImportError:
            rf_mod = None
    if emit is None:
        if notify_mod is not None:
            emit = notify_mod.emit
        else:
            import notify as _notify
            notify_mod = _notify
            emit = _notify.emit

    if allrows is None:
        rows_map = {}
        for p in sorted(glob.glob(os.path.join(flags, "ready", "*.json"))):
            if ".withdrawn" in os.path.basename(p):
                continue
            d = _load(p)
            rid = d.get("id")
            if isinstance(rid, str) and rid:
                rows_map[rid] = d
    else:
        rows_map = dict(allrows)

    alerted = []
    seen_sq = set()
    for name in ("SMOKE-QUEUED.json", "GPU-SMOKE-QUEUED.json"):
        for qp in sorted(glob.glob(os.path.join(flags, "dryrun", "*", name))):
            rid = os.path.basename(os.path.dirname(qp))
            if rid in seen_sq:
                continue
            if (_is_terminal_or_withdrawn(flags, rid)
                    or os.path.exists(os.path.join(flags, "grants", rid + ".grant"))):
                continue
            if any(_pid_alive(_load(os.path.join(flags, "dryrun", rid, n)).get("pid"))
                   for n in ("RUNNING.json", "SMOKE-PLACED.json")):
                continue
            qd = _load(qp)
            manifest = (rows_map.get(rid)
                        or _load(os.path.join(flags, "dryrun", rid, "unpublished.json"))
                        or (qd.get("spec") if isinstance(qd.get("spec"), dict) else {}))
            lp = ((manifest.get("launcher") or {}).get("path") if isinstance(manifest, dict) else None) or ""
            pass_rec = _load(os.path.join(flags, "dryrun", rid, "PASS.json"))
            if pass_rec and lp and os.path.isfile(lp) and pass_rec.get("launcher_sha256") == _sha256_file(lp):
                continue
            at = _iso_epoch(qd.get("queued_at"))
            if at is None:
                try:
                    at = os.path.getmtime(qp)
                except OSError:
                    continue
            try:
                if os.path.getmtime(os.path.join(flags, "grants", rid + ".ended")) >= at:
                    continue
            except OSError:
                pass
            age_s = now - at
            if age_s <= threshold_s:
                continue
            owner = str((qd.get("spec") or {}).get("owner") or (manifest or {}).get("owner") or "")
            disc = f"smoke-queued:{int(at)}"
            seen_sq.add(rid)
            if _already_alerted(notify_mod, flags, "stale-row", rid, disc):
                continue
            age_h = age_s / 3600.0
            msg = (f"STALE-ROW {rid} (owner {owner or '?'}): smoke-queued for {age_h:.1f}h "
                   f"(> {threshold_s / 3600:g}h); inspect `rowflow.py status {rid}` or withdraw")
            try:
                emit(flags, "stale-row", rid, disc, msg, "warning", owner,
                     {"state": "smoke-queued", "marker": qp, "age_s": int(age_s),
                      "age_h": round(age_h, 2), "threshold_s": int(threshold_s), "owner": owner})
                log(f"STALE-ROW {rid} state=smoke-queued age={age_h:.1f}h owner={owner or '?'}")
                alerted.append({"id": rid, "state": "smoke-queued", "owner": owner, "age_s": int(age_s), "marker": qp})
            except Exception as e:  # noqa: BLE001
                log(f"STALE-ROW {rid} (smoke-queued): notify failed: {type(e).__name__}: {e}")

    seen_stopped = set()
    for rid, d in sorted(rows_map.items()):
        if not isinstance(d, dict):
            continue
        if (_is_terminal_or_withdrawn(flags, rid)
                or os.path.exists(os.path.join(flags, "grants", rid + ".ended"))
                or os.path.exists(os.path.join(flags, "grants", rid + ".grant"))):
            continue
        sf = _resolve_stop_path(d, rf_mod=rf_mod)
        if not sf or not os.path.exists(sf):
            continue
        try:
            at = os.path.getmtime(sf)
        except OSError:
            continue
        age_s = now - at
        if age_s <= threshold_s:
            continue
        owner = str(d.get("owner") or "")
        disc = f"stopped:{int(at)}"
        seen_stopped.add(rid)
        if _already_alerted(notify_mod, flags, "stale-row", rid, disc):
            continue
        age_h = age_s / 3600.0
        msg = (f"STALE-ROW {rid} (owner {owner or '?'}): stopped for {age_h:.1f}h "
               f"(> {threshold_s / 3600:g}h, stop_file={sf}); remove STOP file or withdraw `rowflow.py withdraw {rid}`")
        try:
            emit(flags, "stale-row", rid, disc, msg, "warning", owner,
                 {"state": "stopped", "stop_file": sf, "age_s": int(age_s),
                  "age_h": round(age_h, 2), "threshold_s": int(threshold_s), "owner": owner})
            log(f"STALE-ROW {rid} state=stopped age={age_h:.1f}h owner={owner or '?'}")
            alerted.append({"id": rid, "state": "stopped", "owner": owner, "age_s": int(age_s), "stop_file": sf})
        except Exception as e:  # noqa: BLE001
            log(f"STALE-ROW {rid} (stopped): notify failed: {type(e).__name__}: {e}")

    for ep in sorted(glob.glob(os.path.join(flags, "grants", "*.ended"))):
        rid = os.path.basename(ep)[:-6]
        if (rid in seen_stopped or _is_terminal_or_withdrawn(flags, rid)
                or os.path.exists(os.path.join(flags, "grants", rid + ".grant"))):
            continue
        info = _ended_stopped_info(ep)
        if info is None:
            continue
        at, ended_owner = info
        d = rows_map.get(rid) or _load(os.path.join(flags, "dryrun", rid, "unpublished.json"))
        if not isinstance(d, dict) or not d.get("resumable"):
            continue
        age_s = now - at
        if age_s <= threshold_s:
            continue
        owner = str(ended_owner or d.get("owner") or "")
        disc = f"stopped:{int(at)}"
        seen_stopped.add(rid)
        if _already_alerted(notify_mod, flags, "stale-row", rid, disc):
            continue
        age_h = age_s / 3600.0
        msg = (f"STALE-ROW {rid} (owner {owner or '?'}): stopped (resumable rc=75) for {age_h:.1f}h "
               f"(> {threshold_s / 3600:g}h); resume `rowflow.py resume {rid}` or withdraw")
        try:
            emit(flags, "stale-row", rid, disc, msg, "warning", owner,
                 {"state": "stopped", "ended_file": ep, "age_s": int(age_s),
                  "age_h": round(age_h, 2), "threshold_s": int(threshold_s), "owner": owner})
            log(f"STALE-ROW {rid} state=stopped age={age_h:.1f}h owner={owner or '?'}")
            alerted.append({"id": rid, "state": "stopped", "owner": owner, "age_s": int(age_s), "ended_file": ep})
        except Exception as e:  # noqa: BLE001
            log(f"STALE-ROW {rid} (stopped): notify failed: {type(e).__name__}: {e}")

    return alerted


def check(flags, allrows, notify_mod=None, log=print, now=None):
    """Returns the list of owners alerted this call. Also runs stale_row_sweep (the keeper's per-tick entry point)."""
    now = time.time() if now is None else now
    try:
        main_mod = sys.modules.get("__main__")   # the keeper runs rowflow.py as a script: reuse it, do not re-import
        stale_row_sweep(flags, allrows=allrows, now=now, notify_mod=notify_mod, log=log,
                        rf_mod=main_mod if hasattr(main_mod, "resolve_stop_path") else None)
    except Exception as e:  # noqa: BLE001 - the stale sweep never hides the watcher check
        log(f"STALE-ROW sweep failed: {type(e).__name__}: {e}")
    owners = sorted({str((d or {}).get("owner") or "") for d in (allrows or {}).values()} - {""})
    st = _load(_state_path(flags))
    dead, info = dict(st.get("dead") or {}), set(st.get("info_logged") or [])
    alerted = []
    for o in owners:
        hb = os.path.join(hb_dir(flags), o + ".hb")
        try:
            age = now - os.path.getmtime(hb)
        except OSError:
            if o not in info:
                log(f"INFO OWNER-WATCHER-NONE {o}: live rows but no {hb} (watcher never ran); no alert")
                info.add(o)
            continue
        if age <= STALE_S:
            dead.pop(o, None)
            continue
        if o in dead:
            continue   # once per change
        n = sum(1 for d in allrows.values() if str((d or {}).get("owner") or "") == o)
        msg = f"OWNER-WATCHER-DEAD {o}: heartbeat {int(age)} s old (> {STALE_S} s) with {n} live row(s); re-arm watch_rows.sh"
        log(msg)
        if notify_mod is not None:
            try:
                notify_mod.emit(flags, "owner-watcher-dead", "", f"{o}:{int(os.path.getmtime(hb))}", msg, "warning", o,
                                {"owner": o, "heartbeat": hb, "age_s": int(age), "live_rows": n})
            except Exception as e:  # noqa: BLE001
                log(f"OWNER-WATCHER-DEAD {o}: notify failed: {type(e).__name__}: {e}")
        dead[o] = now
        alerted.append(o)
    new = {"dead": dead, "info_logged": sorted(info)}
    if new != {"dead": dict(st.get("dead") or {}), "info_logged": sorted(st.get("info_logged") or [])}:
        _save(_state_path(flags), new)
    return alerted


def main(argv=None):
    ap = argparse.ArgumentParser(description="Owner watcher liveness + stale-row (>6h stopped/smoke-queued) sweep")
    ap.add_argument("--flags", default=os.environ.get("ROWFLOW_FLAGS", "/mnt/raid0/llm/tmp/compute-flags"))
    ap.add_argument("--threshold-h", type=float, default=STALE_ROW_S / 3600.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    logs = []
    res = stale_row_sweep(a.flags, threshold_s=a.threshold_h * 3600.0, log=logs.append if a.json else print)
    if a.json:
        print(json.dumps({"stale_rows": res, "logs": logs}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
