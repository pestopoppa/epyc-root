#!/usr/bin/env python3
"""Export canonical serving scoreboard into epyc-web and sync dashboard snapshot.

Reads ``data/serving_scoreboard.json`` (the single source of truth used live by
the internal ``/benchmarks`` dashboard via ``/api/serving_scoreboard``), strips
internal-only provenance (local filesystem paths, port numbers, internal handoff
IDs), merges the public scoreboard into ``epyc-web/data/catalog.json`` while
preserving historical frozen-v10 matrix/curve records, and optionally syncs the
complete static site into ``dashboard/static/amd-ai-lab/``.

Stdlib-only; zero external dependencies.
"""
from __future__ import annotations

import argparse
import copy
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SCOREBOARD_PATH = ROOT / "data" / "serving_scoreboard.json"
EPYC_WEB_DIR = ROOT / "repos" / "epyc-web"
HUB_SNAPSHOT_DIR = ROOT / "dashboard" / "static" / "amd-ai-lab"

SYNC_FILES = (
    ".nojekyll",
    "README.md",
    "index.html",
    "styles.css",
    "postbios.css",
    "app.js",
    "data/catalog.json",
    "data/recipe.json",
)


def strip_internal(obj: Any) -> Any:
    """Recursively remove ``internal`` and ``internal_store`` keys for public export."""
    if isinstance(obj, dict):
        return {
            k: strip_internal(v)
            for k, v in obj.items()
            if k not in ("internal", "internal_store")
        }
    if isinstance(obj, list):
        return [strip_internal(item) for item in obj]
    return obj


def _has_curated_v11_scoreboard(existing_catalog: dict[str, Any]) -> bool:
    """True when existing_catalog already carries curated v11 cards (short headline_value + matrices)."""
    sb = existing_catalog.get("scoreboard")
    return (
        isinstance(sb, list)
        and len(sb) > 0
        and all(isinstance(row, dict) and bool(row.get("headline_value")) for row in sb)
    )


def build_public_catalog(scoreboard: dict[str, Any], existing_catalog: dict[str, Any]) -> dict[str, Any]:
    """Merge sanitized public scoreboard into epyc-web's catalog.json shape.

    When ``existing_catalog`` already carries the curated production v11 showcase
    scoreboard (short ``headline_value`` / ``headline_unit`` / complete ``ctx_np_matrix``
    cards from ``epyc-web``), preserve all curated showcase fields and refresh only
    the sanitized ``levers`` and ``lever_history_eras`` from ``scoreboard`` so
    snapshot exports never clobber production v11 cards or matrices with stale
    ``candidate_display`` rows.
    """
    pub = strip_internal(copy.deepcopy(scoreboard))
    # Remove internal source_records paths that only resolve inside the private checkout
    pub.pop("source_records", None)
    for lever in pub.get("levers", []):
        lever.pop("handoff", None)

    if _has_curated_v11_scoreboard(existing_catalog):
        out = copy.deepcopy(existing_catalog)
        out["levers"] = pub["levers"]
        out["lever_history_eras"] = pub.get("lever_history_eras", [])
        return out

    champ = pub.get("tracks", {}).get("champion", {})
    staged = champ.get("staged_c27_r4_commits") or []
    staged_clause = (
        f", plus staged C27-r4 MI210 bandwidth commits {', '.join(staged)}"
        if staged
        else ""
    )
    out = {
        "schema": "amd-ai-lab.catalog.v2",
        "as_of": pub["as_of"],
        "generated_at": pub["generated_at"],
        "kernel_policy": (
            "Tracks both the frozen production kernel (v10, ffc1bac82) and the "
            f"verified unified {champ.get('short_label', 'C27-r3 Candidate').replace(' Candidate', '')} "
            f"champion candidate ({champ.get('base_commit', 'e2248eb21')}..{champ.get('tip_commit', 'dc7f6eb49')}"
            f"{staged_clause}) in the post-2026-11-29 DDR5-5600 E22 era. In-flight hybrid milestones "
            "and pre-E22 baselines are labeled explicitly and never mixed with "
            "verified measurements."
        ),
        "era": pub["era"],
        "tracks": pub["tracks"],
        "hardware_envelope": pub["hardware_envelope"],
        "scoreboard": pub["rows"],
        "levers": pub["levers"],
        "lever_history_eras": pub.get("lever_history_eras", []),
        "prompt_sensitivity_note": pub["prompt_sensitivity_note"],
        # Preserve historical frozen-v10 detailed study matrices/curves for modal tabs
        "records": existing_catalog.get("records", []),
    }
    if "cuda_reference_footnotes" in existing_catalog:
        out["cuda_reference_footnotes"] = existing_catalog["cuda_reference_footnotes"]
    return out


def _git_head(repo: Path) -> tuple[str, str]:
    try:
        sha = subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", "--short=7", "HEAD"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        subj = subprocess.check_output(
            ["git", "-C", str(repo), "log", "-1", "--pretty=format:%s"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return sha, subj
    except (OSError, subprocess.SubprocessError):
        return "uncommitted", "local working tree"


def write_publication_md(snapshot_dir: Path, web_dir: Path, as_of: str) -> None:
    sha, subj = _git_head(web_dir)
    text = (
        "# AMD AI Lab dashboard publication\n\n"
        "This directory is the explicit publication snapshot served by the EPYC dashboard\n"
        "hub at `/amd-ai-lab/`.\n\n"
        f"- Source repository: `epyc-web`\n"
        f"- Source commit: `{sha}` (`{subj}`)\n"
        f"- Scoreboard export source: `data/serving_scoreboard.json` (`as_of: {as_of}`)\n"
        "- Snapshot purpose: outward-facing project status & hardware achievement page\n"
        "  showcasing verified serving speeds for both frozen production `v10` (`ffc1bac82`)\n"
        "  and the unified `C25/C26` champion candidate (`e2248eb21..3e74a8ef1`) in the\n"
        "  post-2026-11-29 DDR5-5600 `E22` memory-bandwidth era.\n"
        "- Internal minutiae (exact artifact paths, TBO/KLD/SHA verification gates, kernel\n"
        "  env flags, and handoff links) are intentionally stripped from this public export\n"
        "  and served on the internal `/benchmarks` dashboard via `/api/serving_scoreboard`.\n"
        "- In-flight hybrid milestones (DeepSeek-V4.1-Flash & Qwen3.8-Flash-Next hybrid)\n"
        "  and pre-E22 baselines (ERNIE-Image-Turbo) carry explicit status badges and are\n"
        "  never presented as verified E22 measurements.\n"
    )
    (snapshot_dir / "PUBLICATION.md").write_text(text, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scoreboard", type=Path, default=SCOREBOARD_PATH)
    parser.add_argument("--web-dir", type=Path, default=EPYC_WEB_DIR)
    parser.add_argument("--snapshot-dir", type=Path, default=HUB_SNAPSHOT_DIR)
    parser.add_argument("--no-sync-snapshot", action="store_true",
                        help="Only update epyc-web/data/catalog.json without copying to dashboard/static/amd-ai-lab")
    parser.add_argument("--snapshot-only", action="store_true",
                        help="Read/write only <snapshot-dir>/data/catalog.json; never touch --web-dir "
                             "or PUBLICATION.md")
    args = parser.parse_args()

    scoreboard = json.loads(args.scoreboard.read_text(encoding="utf-8"))
    if args.snapshot_only:
        snap_catalog = args.snapshot_dir / "data" / "catalog.json"
        existing = json.loads(snap_catalog.read_text(encoding="utf-8")) if snap_catalog.exists() else {}
        public_catalog = build_public_catalog(scoreboard, existing)
        snap_catalog.write_text(json.dumps(public_catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote {snap_catalog} ({len(public_catalog['levers'])} levers, "
              f"{len(public_catalog['lever_history_eras'])} eras)")
        return 0
    catalog_path = args.web_dir / "data" / "catalog.json"
    existing_catalog = json.loads(catalog_path.read_text(encoding="utf-8")) if catalog_path.exists() else {}

    public_catalog = build_public_catalog(scoreboard, existing_catalog)
    catalog_path.write_text(json.dumps(public_catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {catalog_path} ({len(public_catalog['scoreboard'])} scoreboard rows, {len(public_catalog['records'])} historical v10 records)")

    if not args.no_sync_snapshot:
        for rel in SYNC_FILES:
            src = args.web_dir / rel
            dst = args.snapshot_dir / rel
            if not src.exists():
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        write_publication_md(args.snapshot_dir, args.web_dir, scoreboard["as_of"])
        print(f"Synced publication snapshot -> {args.snapshot_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
