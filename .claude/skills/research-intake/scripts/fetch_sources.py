#!/usr/bin/env python3
"""Lossless Stage-1/2 source fetcher for research-intake runs (policy stage2-quality/v1).

Usage:
  fetch_sources.py --manifest <manifest.json> --out-dir <run_dir>
                   [--raw-root /mnt/raid0/llm/state/vidya/raw-anchors] [--timeout 45]

* Resolves every arXiv id in ONE export.arxiv.org batch query before fetching. An id the
  API does not resolve is recorded as ``version_resolution: "unresolved"`` with
  ``arxiv_version: null``; there is no ``v1`` fallback.
* Fetches through ``machine_anchor.fetch_document`` (content-addressed raw retention), with
  full-PDF fallback for arXiv wrapper/missing HTML and ``.pdf`` URLs (all pages, no
  truncation), full GitHub PR diffs (no truncation), GitHub README/LICENSE/subpath files
  and Hugging Face README (+ config.json for models). GitHub release tags, commits,
  issue threads and directory listings use the GitHub API.
* Immediately writes ``<run_dir>/meta/<id>.json`` via ``html_sidecar`` and the extracted
  full text to ``<run_dir>/text/<id>.txt``, then ``<run_dir>/manifest_resolved.json``.
* Exits 1 if any required sidecar could not be built, 2 on bad arguments/manifest.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

REPO_ROOT = Path(__file__).resolve().parents[4]
VIDYA = REPO_ROOT / "scripts" / "vidya"
DEFAULT_RAW_ROOT = "/mnt/raid0/llm/state/vidya/raw-anchors"
UA = {"User-Agent": "epyc-intake-fetch/1.0"}
ARXIV_ID = re.compile(r"(\d{4}\.\d{4,5})(?:v(\d+))?")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _modules():
    if str(VIDYA) not in sys.path:
        sys.path.insert(0, str(VIDYA))
    import html_sidecar  # noqa: PLC0415 - sibling-owned module, imported at runtime
    import machine_anchor  # noqa: PLC0415
    import raw_anchor_store  # noqa: PLC0415
    return machine_anchor, raw_anchor_store, html_sidecar


def arxiv_base(url: str) -> str | None:
    if "arxiv.org/" not in url and "alphaxiv.org/" not in url:
        return None
    m = ARXIV_ID.search(urlsplit(url).path)
    return m.group(1) if m else None


def resolve_arxiv_metadata(
    bases: list[str], *, timeout: int = 45
) -> tuple[dict[str, int], dict[str, list[str]]]:
    """One batch API call; returns versions and authors by base. Missing keys are unresolved."""
    if not bases:
        return {}, {}
    url = f"https://export.arxiv.org/api/query?id_list={','.join(sorted(set(bases)))}&max_results={len(set(bases)) + 5}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as resp:
            root = ET.fromstring(resp.read())
    except Exception as exc:  # noqa: BLE001 - every id stays unresolved
        print(f"WARN arXiv batch API failed ({exc}); all arXiv ids unresolved", file=sys.stderr)
        return {}, {}
    ns = {"a": "http://www.w3.org/2005/Atom"}
    out: dict[str, int] = {}
    authors: dict[str, list[str]] = {}
    for entry in root.findall("a:entry", ns):
        m = re.search(r"arxiv\.org/abs/(\d{4}\.\d{4,5})v(\d+)", entry.findtext("a:id", "", ns) or "")
        if m:
            out[m.group(1)] = int(m.group(2))
            authors[m.group(1)] = [
                name for author in entry.findall("a:author", ns)
                if (name := " ".join(author.findtext("a:name", "", ns).split()))
                and name.lower() != "unknown"
            ]
    return out, authors


def resolve_arxiv_versions(bases: list[str], *, timeout: int = 45) -> dict[str, int]:
    """Backwards-compatible version-only view of the batch metadata response."""
    return resolve_arxiv_metadata(bases, timeout=timeout)[0]


def _get(url: str, timeout: int) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as resp:
        return resp.read()


def _pdf_text(raw: bytes) -> str:
    import pymupdf  # noqa: PLC0415
    with pymupdf.open(stream=raw, filetype="pdf") as doc:
        return "\n".join(f"--- PAGE {i + 1}/{len(doc)} ---\n" + page.get_text() for i, page in enumerate(doc))


class Fetcher:
    def __init__(self, out_dir: Path, raw_root: Path, timeout: int, versions: dict[str, int],
                 authors: dict[str, list[str]] | None = None):
        self.out = out_dir
        self.raw_root = raw_root
        self.timeout = timeout
        self.versions = versions
        self.authors = authors or {}
        self.ma, self.store, self.sidecar = _modules()
        for d in ("meta", "text", "raw", "extras"):
            (out_dir / d).mkdir(parents=True, exist_ok=True)

    # -- primitives ---------------------------------------------------------------
    def anchored(self, url: str):
        """(text, artifact) via machine_anchor; artifact None means not retained."""
        return self.ma.fetch_document(url, timeout=self.timeout)

    def raw_path(self, artifact: dict) -> str:
        return str(self.raw_root / artifact["relative_path"])

    def sidecar_from_artifact(self, artifact: dict, eid: str, **kw) -> Path:
        return self.sidecar.write_sidecar_from_artifact(artifact, eid, self.out / "meta", root=self.raw_root, **kw)

    def retain_pdf(self, raw: bytes, eid: str, url: str) -> tuple[str, dict | None]:
        """Try content-addressed retention; the store only admits text media, so keep a local copy too."""
        artifact = None
        try:
            artifact = self.store.store_raw_bytes(raw, {
                "entry_url": url, "requested_url": url, "effective_url": url, "retrieved_at_utc": _now(),
                "media_type": "application/pdf", "extractor_id": "research-intake/fetch_sources-pdf/v1",
                "extractor_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, root=self.raw_root)
        except self.store.ArtifactUnavailable:
            artifact = None
        local = self.out / "raw" / f"{eid}.pdf"
        local.write_bytes(raw)
        return str(local), artifact

    # -- source kinds ------------------------------------------------------------
    def fetch_pdf(self, row: dict, url: str, **kw) -> dict:
        eid = row["id"]
        raw = _get(url, self.timeout)
        if not raw.startswith(b"%PDF-"):
            raise ValueError(f"{url} did not return a PDF")
        raw_path, artifact = self.retain_pdf(raw, eid, url)
        text = _pdf_text(raw)
        meta = self.sidecar.write_sidecar(raw, url, eid, self.out / "meta", effective_url=url,
                                          media_type="application/pdf", source_category=kw.pop("source_category", "paper"),
                                          **kw)
        return {"text": text, "meta_path": str(meta), "raw_path": raw_path, "source_artifact": artifact,
                "effective_url": url, "anchored": False, "custody": "retained_pdf_unanchored"}

    def fetch_arxiv(self, row: dict, base: str) -> dict:
        ver = self.versions.get(base)
        res = {"arxiv_base": base, "arxiv_version": ver, "version_resolution": "resolved" if ver else "unresolved"}
        if ver is None:
            return {**res, "fetch_status": "version_unresolved"}
        vid = f"{base}v{ver}"
        url = f"https://arxiv.org/abs/{vid}"
        kw = dict(extra_authors=self.authors.get(base), source_category="paper", version_resolution="resolved", arxiv_base=base, arxiv_version=ver)
        text, artifact = self.anchored(url)
        if artifact and text:
            meta = self.sidecar_from_artifact(artifact, row["id"], source_url=url, **kw)
            m = json.loads(meta.read_text(encoding="utf-8"))
            if not m.get("is_abstract_or_error_wrapper"):
                return {**res, "text": text, "meta_path": str(meta), "raw_path": self.raw_path(artifact),
                        "source_artifact": artifact, "effective_url": artifact["effective_url"], "anchored": True,
                        "fetch_status": "ok"}
            html_meta = meta.rename(self.out / "extras" / f"{row['id']}__html_wrapper.json")
            (self.out / "extras" / f"{row['id']}__html_wrapper.txt").write_text(text, encoding="utf-8")
            res["wrapper_meta_path"] = str(html_meta)
        got = self.fetch_pdf(row, f"https://arxiv.org/pdf/{vid}", **kw)
        return {**res, **got, "fetch_status": "pdf_fallback"}

    def gh_api(self, endpoint: str, *options: str) -> bytes:
        result = subprocess.run(
            ["gh", "api", "--hostname", "github.com", "--method", "GET", *options, endpoint],
            capture_output=True, timeout=self.timeout, check=True,
        )
        return result.stdout

    def github_directory(self, repo_api: str, ref: str, path: str, endpoint: str) -> list:
        entries = json.loads(self.gh_api(endpoint))
        if not isinstance(entries, list):
            raise ValueError(f"{endpoint} is not a directory")
        if len(entries) < 1000:
            return entries
        # The Contents API caps directories at 1,000 entries. Walk Git trees by SHA
        # so the fallback stays on one revision and avoids recursive tree limits.
        commit = json.loads(self.gh_api(f"{repo_api}/commits/{ref}"))
        sha = commit["commit"]["tree"]["sha"]
        for component in [*unquote(path).split("/"), None] if path else [None]:
            tree = json.loads(self.gh_api(f"{repo_api}/git/trees/{sha}"))
            if tree.get("truncated"):
                raise ValueError(f"{endpoint} returned a truncated Git tree")
            if component is not None:
                sha = next(entry["sha"] for entry in tree["tree"]
                           if entry["type"] == "tree" and entry["path"] == component)
        prefix = f"{unquote(path)}/" if path else ""
        return [{**entry, "path": prefix + entry["path"]} for entry in tree["tree"]]

    def fetch_github_api(self, row: dict, url: str, repo_api: str, route: list[str]) -> dict:
        kind = route[0]
        category = "repo"
        if kind == "releases":
            tag = quote(unquote("/".join(route[2:])), safe="")
            endpoint = f"{repo_api}/releases/tags/{tag}"
            release = json.loads(self.gh_api(endpoint))
            text = f"# {release.get('name') or release['tag_name']}\n\n{release['body'] or ''}"
        elif kind == "commit":
            ref = quote(unquote(route[1]), safe="")
            endpoint = f"{repo_api}/commits/{ref}"
            metadata = json.loads(self.gh_api(endpoint))
            diff = self.gh_api(endpoint, "-H", "Accept: application/vnd.github.diff").decode("utf-8")
            text = f"# Commit {metadata['sha']}\n\n{json.dumps(metadata, ensure_ascii=False, indent=2)}\n\n{diff}"
        elif kind == "issues":
            category = "issue"
            endpoint = f"{repo_api}/issues/{route[1]}"
            issue = json.loads(self.gh_api(endpoint))
            pages = json.loads(self.gh_api(f"{endpoint}/comments?per_page=100", "--paginate", "--slurp"))
            sections = [f"# Issue #{route[1]}: {issue['title']}\n\n{issue['body'] or ''}"]
            for page in pages:
                for comment in page:
                    author = (comment.get("user") or {}).get("login", "unknown")
                    sections.append(f"## Comment by {author}\n{comment['html_url']}\n\n{comment['body'] or ''}")
            text = "\n\n".join(sections)
        else:
            ref = quote(unquote(route[1]), safe="")
            path = quote(unquote("/".join(route[2:])), safe="/")
            endpoint = f"{repo_api}/contents/{path}?ref={ref}" if path else f"{repo_api}/contents?ref={ref}"
            entries = self.github_directory(repo_api, ref, path, endpoint)
            text = f"# Directory {unquote(path) or '/'} at {unquote(ref)}\n\n" + "\n".join(
                f"{entry['type']} {entry['path']} ({entry['sha']}) {entry.get('html_url') or ''}".rstrip()
                for entry in entries
            )
        raw = text.encode("utf-8")
        artifact = self.store.store_raw_bytes(raw, {
            "entry_url": url, "requested_url": f"https://api.github.com/{endpoint}",
            "effective_url": url, "retrieved_at_utc": _now(), "media_type": "text/plain",
            "extractor_id": self.ma.EXTRACTOR_ID,
            "extractor_sha256": self.ma._extractor_sha256(),
        }, root=self.raw_root)
        meta = self.sidecar_from_artifact(artifact, row["id"], source_url=url, source_category=category)
        return {"text": text, "meta_path": str(meta), "raw_path": self.raw_path(artifact),
                "source_artifact": artifact, "effective_url": url, "anchored": True,
                "extras": [], "fetch_status": "ok"}

    def fetch_github(self, row: dict, url: str) -> dict:
        p = urlsplit(url)
        bits = [b for b in p.path.strip("/").split("/") if b]
        route = bits[2:]
        if (
            (len(route) >= 3 and route[:2] == ["releases", "tag"])
            or (len(route) >= 2 and route[0] == "tree")
            or (len(route) == 2 and route[0] == "commit")
            or (len(route) == 2 and route[0] == "issues" and route[1].isdigit())
        ):
            owner = quote(unquote(bits[0]), safe="")
            repo = quote(unquote(bits[1]).removesuffix(".git"), safe="")
            return self.fetch_github_api(row, url, f"repos/{owner}/{repo}", route)
        if p.path.lower().endswith(".pdf"):
            return {**self.fetch_pdf(row, url, source_category=row.get("source_category") or "paper"),
                    "fetch_status": "pdf", "version_resolution": "not_applicable"}
        owner, repo = bits[0], bits[1].removesuffix(".git")
        extras: list[dict] = []
        if len(bits) >= 4 and bits[2] == "pull" and bits[3].isdigit():
            text, artifact = self.anchored(f"https://github.com/{owner}/{repo}/pull/{bits[3]}")
            if not artifact:
                return {"fetch_status": "miss"}
            meta = self.sidecar_from_artifact(artifact, row["id"], source_url=url, source_category="pr")
            diff = self.out / "extras" / f"{row['id']}__pr.diff"
            try:
                diff.write_bytes(_get(f"https://github.com/{owner}/{repo}/pull/{bits[3]}.diff", self.timeout))
            except Exception:  # noqa: BLE001 - try gh CLI
                r = subprocess.run(["gh", "pr", "diff", bits[3], "-R", f"{owner}/{repo}"], capture_output=True,
                                   timeout=self.timeout * 4, check=False)
                if r.returncode == 0:
                    diff.write_bytes(r.stdout)
            if diff.exists():
                extras.append({"kind": "pr_diff", "path": str(diff),
                               "sha256": hashlib.sha256(diff.read_bytes()).hexdigest()})
            return {"text": text, "meta_path": str(meta), "raw_path": self.raw_path(artifact),
                    "source_artifact": artifact, "effective_url": artifact["effective_url"], "anchored": True,
                    "extras": extras, "fetch_status": "ok"}
        ref, sub = "HEAD", ""
        if len(bits) >= 4 and bits[2] == "blob":
            ref, sub = bits[3], "/".join(bits[4:])
        raw_base = f"https://raw.githubusercontent.com/{owner}/{repo}/{ref}"
        primary = None
        if len(bits) >= 4 and bits[2] == "blob":
            primary = (f"{raw_base}/{sub}",) + self.anchored(f"{raw_base}/{sub}")
        readme_dir = f"{raw_base}/{sub}".rstrip("/")
        for name in ("README.md", "readme.md", "README.rst", "README"):
            t, a = self.anchored(f"{readme_dir}/{name}")
            if a:
                if primary is None:
                    primary = (f"{readme_dir}/{name}", t, a)
                else:
                    extras.append(self._extra(row["id"], "readme", t, a))
                break
        page_t, page_a = self.anchored(url)
        if page_a:
            if primary is None or not primary[2]:
                primary = (url, page_t, page_a)
            else:
                pm = self.sidecar_from_artifact(page_a, f"{row['id']}__page", source_url=url, source_category="repo")
                extras.append({"kind": "page", "meta_path": str(pm), "raw_path": self.raw_path(page_a)})
        if not primary or not primary[2]:
            return {"fetch_status": "miss"}
        src, text, artifact = primary
        meta = self.sidecar_from_artifact(artifact, row["id"], source_url=src, source_category="repo")
        lt, la = None, None
        for name in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING"):
            lt, la = self.anchored(f"https://raw.githubusercontent.com/{owner}/{repo}/{ref}/{name}")
            if la:
                extras.append(self._extra(row["id"], "license", lt, la))
                m = json.loads(meta.read_text(encoding="utf-8"))
                m["article"].setdefault("license_signals", []).append({
                    "channel": "license_file", "text": (lt or "").strip().splitlines()[0][:200] if lt else "",
                    "url": la["effective_url"], "producer": "fetch_sources"})
                meta.write_text(json.dumps(m, sort_keys=True, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                break
        return {"text": text, "meta_path": str(meta), "raw_path": self.raw_path(artifact), "source_artifact": artifact,
                "effective_url": artifact["effective_url"], "anchored": True, "extras": extras, "fetch_status": "ok"}

    def fetch_hf_collection_api(self, eid: str, url: str) -> dict:
        path = self.out / "extras" / f"{eid}__collection_api.json"
        result = {"collection_api_path": str(path), "collection_item_count": 0}
        try:
            raw = _get("https://huggingface.co/api" + urlsplit(url).path.rstrip("/"), self.timeout)
            payload = json.loads(raw)
            count = len(payload.get("items", []))
            path.write_bytes(raw)
            result.update(collection_api_status="ok", collection_item_count=count)
        except Exception as exc:  # noqa: BLE001 - supplementary API must not fail the fetch
            result["collection_api_status"] = f"error:{exc}"
            print(f"WARN HF collection API failed ({exc})", file=sys.stderr)
        return result

    def fetch_hf(self, row: dict, url: str) -> dict:
        if re.fullmatch(r"/collections/[^/]+/[^/]+/?", urlsplit(url).path):
            collection = self.fetch_hf_collection_api(row["id"], url)
            try:
                text, artifact = self.anchored(url)
                got = {"fetch_status": "miss"}
                if artifact:
                    meta = self.sidecar_from_artifact(artifact, row["id"], source_url=url)
                    got = {"text": text, "meta_path": str(meta),
                           "raw_path": self.raw_path(artifact), "source_artifact": artifact,
                           "effective_url": artifact["effective_url"], "anchored": True,
                           "fetch_status": "ok"}
            except Exception as exc:  # noqa: BLE001 - preserve collection API outcome
                got = {"fetch_status": "error", "error": str(exc)}
            got.update(collection)
            return got
        p = urlsplit(url)
        bits = [b for b in p.path.strip("/").split("/") if b]
        kind = bits[0] if bits and bits[0] in ("datasets", "spaces") else "model"
        repo_bits = bits[1:3] if kind != "model" else bits[:2]
        prefix = f"https://huggingface.co/{kind + '/' if kind != 'model' else ''}{'/'.join(repo_bits)}"
        if "/blob/" in url:
            first = url.replace("/blob/", "/raw/")
        else:
            first = f"{prefix}/raw/main/README.md"
        text, artifact = self.anchored(first)
        src = first
        if not artifact:
            text, artifact = self.anchored(url)
            src = url
        if not artifact:
            return {"fetch_status": "miss"}
        meta = self.sidecar_from_artifact(artifact, row["id"], source_url=src,
                                          source_category="model_card" if kind == "model" else "repo")
        extras = []
        if kind == "model":
            ct, ca = self.anchored(f"{prefix}/raw/main/config.json")
            if ct:
                extras.append(self._extra(row["id"], "config", ct, ca))
        return {"text": text, "meta_path": str(meta), "raw_path": self.raw_path(artifact), "source_artifact": artifact,
                "effective_url": artifact["effective_url"], "anchored": True, "extras": extras, "fetch_status": "ok"}

    def _extra(self, eid: str, kind: str, text: str | None, artifact: dict | None) -> dict:
        path = self.out / "extras" / f"{eid}__{kind}.txt"
        path.write_text(text or "", encoding="utf-8")
        return {"kind": kind, "path": str(path), "source_artifact": artifact,
                "raw_path": self.raw_path(artifact) if artifact else None}

    # -- dispatch ----------------------------------------------------------------
    def process(self, row: dict) -> dict:
        eid, url = str(row["id"]), str(row.get("url") or "")
        out = dict(row)
        try:
            if url.startswith("inline:"):
                tp = self.out / "text" / f"{eid}.txt"
                tp.write_text(str(row.get("inline_text") or ""), encoding="utf-8")
                got = {"text_only": True, "fetch_status": "inline", "anchored": False,
                       "version_resolution": "not_applicable"}
                out.update(got, text_path=str(tp))
                return out
            base = arxiv_base(url)
            host = (urlsplit(url).hostname or "").lower().removeprefix("www.")
            if base:
                got = self.fetch_arxiv(row, base)
            elif host == "github.com":
                got = self.fetch_github(row, url)
            elif urlsplit(url).path.lower().endswith(".pdf"):
                got = {**self.fetch_pdf(row, url, source_category=row.get("source_category") or "paper"),
                       "fetch_status": "pdf", "version_resolution": "not_applicable"}
            elif host == "huggingface.co":
                got = self.fetch_hf(row, url)
            else:
                text, artifact = self.anchored(url)
                if artifact:
                    meta = self.sidecar_from_artifact(artifact, eid, source_url=url,
                                                      source_category=row.get("source_category") or "blog")
                    got = {"text": text, "meta_path": str(meta), "raw_path": self.raw_path(artifact),
                           "source_artifact": artifact, "effective_url": artifact["effective_url"], "anchored": True,
                           "fetch_status": "ok"}
                else:
                    got = {"fetch_status": "miss"}
        except Exception as exc:  # noqa: BLE001 - recorded per entry; exit code reflects it
            got = {"fetch_status": "error", "error": f"{type(exc).__name__}: {exc}"}
        text = got.pop("text", None)
        if text:
            tp = self.out / "text" / f"{eid}.txt"
            tp.write_text(text, encoding="utf-8")
            got["text_path"] = str(tp)
        if got.get("meta_path"):
            m = json.loads(Path(got["meta_path"]).read_text(encoding="utf-8"))
            got["raw_sha256"] = m.get("raw_sha256")
            got.setdefault("version_resolution", m.get("version_resolution"))
            got.setdefault("arxiv_version", m.get("arxiv_version"))
        got.setdefault("version_resolution", "not_applicable")
        got.setdefault("arxiv_version", None)
        got["fetched_at"] = _now()
        out.update(got)
        return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--raw-root", type=Path, default=Path(os.environ.get("EPYC_VIDYA_RAW_ANCHOR_ROOT") or DEFAULT_RAW_ROOT))
    ap.add_argument("--timeout", type=int, default=45)
    ap.add_argument("--update-manifest", action="store_true")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--extra-arxiv", default="", help="comma-separated re-encounter ids to version-resolve too")
    args = ap.parse_args(argv)
    try:
        data = json.loads(args.manifest.read_text(encoding="utf-8"))
        rows = data.get("entries") if isinstance(data, dict) else data
        if not isinstance(rows, list) or not all(isinstance(r, dict) and r.get("id") for r in rows):
            raise ValueError("manifest must be a list (or {entries}) of objects with id")
    except (OSError, ValueError) as exc:
        print(f"ERROR manifest: {exc}", file=sys.stderr)
        return 2
    os.environ["EPYC_VIDYA_RAW_ANCHOR_ROOT"] = str(args.raw_root)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    bases = [b for b in (arxiv_base(str(r.get("url") or "")) for r in rows) if b]
    bases += [x.strip() for x in args.extra_arxiv.split(",") if x.strip()]
    versions, authors = resolve_arxiv_metadata(bases, timeout=args.timeout)
    print(f"arXiv versions resolved: {len(versions)}/{len(set(bases))}")
    fetcher = Fetcher(args.out_dir, args.raw_root, args.timeout, versions, authors)
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as ex:
        resolved = list(ex.map(fetcher.process, rows))
    output = {
        "fetched_at": _now(), "raw_root": str(args.raw_root), "arxiv_versions": versions,
        "extra_arxiv_versions": {b: versions.get(b) for b in args.extra_arxiv.split(",") if b.strip()},
        "entries": resolved}
    (args.out_dir / "manifest_resolved.json").write_text(
        json.dumps(output, indent=2) + "\n", encoding="utf-8")
    if args.update_manifest:
        backup = args.manifest.parent / "manifest_input.json"
        if not backup.exists():
            with backup.open("xb") as stream:
                stream.write(args.manifest.read_bytes())
        merged = dict(data) if isinstance(data, dict) else {}
        merged.update({key: output[key] for key in ("entries", "fetched_at", "raw_root", "arxiv_versions")})
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=args.manifest.parent,
                                             prefix=".manifest-", delete=False) as stream:
                temporary = Path(stream.name)
                json.dump(merged, stream, indent=2)
                stream.write("\n")
            temporary.replace(args.manifest)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    failed = [r["id"] for r in resolved if not r.get("text_only") and not r.get("meta_path")]
    for r in resolved:
        print(f"{r.get('fetch_status', '?'):18s} {r['id']} {r.get('version_resolution', '')} "
              f"{'meta' if r.get('meta_path') else 'NO-META'} {str(r.get('url'))[:80]}")
    if failed:
        print(f"FAILED: {len(failed)} required sidecar(s) missing: {', '.join(failed)}", file=sys.stderr)
        return 1
    print(f"OK: {len(resolved)} entries; manifest_resolved.json written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
