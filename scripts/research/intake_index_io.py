"""Shared reader/writer for the research intake index (INTAKE-INDEX-SHARD-1).

The index used to be one monolithic ``research/intake_index.yaml`` (a top-level YAML list). It is now
stored as plain UTF-8 YAML range shards under ``research/intake_index/``::

    research/intake_index/manifest.yaml
    research/intake_index/part-0001-0500.yaml     # entries 1..500 (ordinal, not id number)
    research/intake_index/part-0501-1000.yaml
    ...

Every shard is a *verbatim text slice* of the monolithic file, cut at top-level ``- `` entry starts
(column-0 ``#`` comment lines travel with the entry they precede). So concatenating the shards in order
reproduces the monolithic bytes exactly (``read_index_text``), and each shard is itself a valid YAML
list of whole entries. Every helper here accepts either layout, so callers pass whatever path they
have: the monolithic file, the shard directory, or the old ``.../intake_index.yaml`` path after it was
removed (it falls back to the sibling ``.../intake_index/`` directory).
"""

from __future__ import annotations

import itertools
import os
import re
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INDEX = ROOT / "research" / "intake_index.yaml"
MANIFEST_NAME = "manifest.yaml"
MANIFEST_SCHEMA = "epyc.intake_index_shards.v1"
DEFAULT_CHUNK = 1000
SHARD_BYTE_LIMIT = 15 * 1024 * 1024  # hard ceiling (15 MiB); every shard must stay strictly below it
SOFT_SHARD_BYTES = 12 * 1024 * 1024  # appends roll a new shard before a shard grows past this

_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
_PART_RE = re.compile(r"^part-(\d+)-(\d+)\.yaml$")
# Top-level entry keys sit at indent 2 (or follow the `- ` of the entry's first line).
_ID_RE = re.compile(r"^(?:- |  )id:\s*['\"]?(intake-(\d+))['\"]?\s*$")

MONOLITHIC = "monolithic"
SHARDED = "sharded"


class NoAliasSafeDumper(yaml.SafeDumper):
    def ignore_aliases(self, data: Any) -> bool:
        return True


# ----------------------------------------------------------------------------------------------
# Location
# ----------------------------------------------------------------------------------------------

def resolve_index_location(path: str | os.PathLike | None = None) -> tuple[str, Path]:
    """Return ``(kind, path)`` with kind ``"monolithic"`` (a YAML file) or ``"sharded"`` (a dir).

    A missing ``X.yaml`` falls back to a sibling ``X/`` shard directory; a missing ``X/`` falls back
    to a sibling ``X.yaml``. Raises FileNotFoundError when neither exists.
    """
    p = Path(path) if path is not None else DEFAULT_INDEX
    if p.is_dir():
        return SHARDED, p
    if p.is_file():
        return MONOLITHIC, p
    if p.suffix in (".yaml", ".yml"):
        sib = p.with_suffix("")
        if sib.is_dir():
            return SHARDED, sib
    else:
        for ext in (".yaml", ".yml"):
            sib = p.with_name(p.name + ext)
            if sib.is_file():
                return MONOLITHIC, sib
    raise FileNotFoundError(f"intake index not found at {p} (nor a sibling shard directory)")


def index_exists(path: str | os.PathLike | None = None) -> bool:
    try:
        resolve_index_location(path)
    except FileNotFoundError:
        return False
    return True


def shard_files(directory: Path) -> list[Path]:
    """Shard files of a shard directory, ordered by their first ordinal (numeric, not lexical)."""
    parts = []
    for f in Path(directory).iterdir():
        m = _PART_RE.match(f.name)
        if m and f.is_file():
            parts.append((int(m.group(1)), f))
    return [f for _, f in sorted(parts)]


def index_files(path: str | os.PathLike | None = None) -> list[Path]:
    """The physical YAML file(s) holding the index, in entry order."""
    kind, p = resolve_index_location(path)
    return [p] if kind == MONOLITHIC else shard_files(p)


# ----------------------------------------------------------------------------------------------
# Reading
# ----------------------------------------------------------------------------------------------

def read_index_text(path: str | os.PathLike | None = None) -> str:
    """Full index text; for a shard dir this is the byte-identical monolithic reconstruction."""
    return "".join(f.read_text(encoding="utf-8") for f in index_files(path))


def _yaml_references(text: str) -> Iterator[yaml.AnchorToken | yaml.AliasToken]:
    if "&" in text or "*" in text:
        for token in yaml.scan(text, Loader=_LOADER):
            if isinstance(token, (yaml.AnchorToken, yaml.AliasToken)):
                yield token


def _join_shard_bytes(parts: list[bytes]) -> bytes:
    """Scope legacy anchors only when their names collide across shards."""
    seen = set()
    collision = False
    references = {}
    for ordinal, data in enumerate(parts):
        if b"&" not in data and b"*" not in data:
            continue
        tokens = list(_yaml_references(data.decode("utf-8")))
        if tokens:
            references[ordinal] = tokens
            names = {token.value for token in tokens if isinstance(token, yaml.AnchorToken)}
            collision |= bool(seen & names)
            seen.update(names)
    if not collision:
        return b"".join(parts)

    for ordinal, tokens in references.items():
        text = parts[ordinal].decode("utf-8")
        # Scanner marks are character offsets. Insert the prefix after the token's & or *,
        # leaving comments, quoted values and block scalars intact.
        segments = []
        at = 0
        for token in tokens:
            name_start = token.start_mark.index + 1
            segments.extend((text[at:name_start], f"shard{ordinal}_"))
            at = name_start
        segments.append(text[at:])
        parts[ordinal] = "".join(segments).encode("utf-8")
    return b"".join(parts)


def read_index_bytes(path: str | os.PathLike | None = None, *, scope_anchors: bool = False) -> bytes:
    """Read the raw index bytes, optionally scoping legacy anchors for single-document parsing."""
    kind, p = resolve_index_location(path)
    if kind == MONOLITHIC:
        return p.read_bytes()
    parts = [f.read_bytes() for f in shard_files(p)]
    return _join_shard_bytes(parts) if scope_anchors else b"".join(parts)


def _load_file(f: Path, loader: Any = None) -> Any:
    with open(f, encoding="utf-8") as fh:
        return yaml.load(fh, Loader=loader or _LOADER)


def load_intake_index(path: str | os.PathLike | None = None, *, loader: Any = None) -> Any:
    """Parsed index: a list of entry dicts (or the monolithic document as-is if it is not a list)."""
    files = index_files(path)
    if len(files) == 1:
        return _load_file(files[0], loader)
    out: list[Any] = []
    for f in files:
        data = _load_file(f, loader)
        if data is None:
            continue
        if not isinstance(data, list):
            raise TypeError(f"{f}: shard is not a YAML list of entries")
        out.extend(data)
    return out


def load_entries(path: str | os.PathLike | None = None, *, loader: Any = None) -> list[dict]:
    """Entries list regardless of document shape (bare list or ``{entries: [...]}``)."""
    data = load_intake_index(path, loader=loader)
    if data is None:
        return []
    if isinstance(data, dict):
        return list(data.get("entries") or [])
    return list(data)


def iter_intake_entries(path: str | os.PathLike | None = None, *, loader: Any = None) -> Iterator[dict]:
    """Yield entries one shard at a time (only one shard is parsed in memory at once)."""
    for f in index_files(path):
        data = _load_file(f, loader)
        if isinstance(data, dict):
            data = data.get("entries") or []
        yield from data or []


def load_with(path: str | os.PathLike | None,
              load_file: Callable[[Path], Any]) -> tuple[list[Any], list[tuple[Path, Any]]]:
    """Run a caller-supplied per-file loader over every index file; returns (entries, per-file raw)."""
    per_file = [(f, load_file(f)) for f in index_files(path)]
    entries: list[Any] = []
    for _, data in per_file:
        if isinstance(data, dict):
            data = data.get("entries") or []
        entries.extend(data or [])
    return entries, per_file


# ----------------------------------------------------------------------------------------------
# Text splitting
# ----------------------------------------------------------------------------------------------

def split_entry_chunks(text: str) -> tuple[str, list[str]]:
    """Split index text into ``(preamble, [entry_text, ...])``; ``preamble + "".join(chunks) == text``.

    An entry starts at a column-0 ``- `` line; contiguous column-0 ``#`` comment lines immediately
    before it belong to it.
    """
    lines = text.splitlines(keepends=True)
    starts: list[int] = []
    for i, ln in enumerate(lines):
        if ln.startswith("- ") or ln.rstrip("\r\n") == "-":
            s = i
            while s > 0 and lines[s - 1].startswith("#"):
                s -= 1
            starts.append(s)
    if not starts:
        return text, []
    pre = "".join(lines[: starts[0]])
    bounds = starts + [len(lines)]
    return pre, ["".join(lines[a:b]) for a, b in itertools.pairwise(bounds)]


def _part_name(first: int, chunk: int) -> str:
    return f"part-{first:04d}-{first + chunk - 1:04d}.yaml"


def _entry_id(chunk: str) -> str | None:
    for ln in chunk.splitlines():
        m = _ID_RE.match(ln)
        if m:
            return m.group(1)
    return None


def _write_atomic(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _reject_yaml_references(text: str) -> None:
    token = next(_yaml_references(text), None)
    if token is not None:
        raise ValueError(f"YAML anchors and aliases are forbidden in intake writes (line {token.start_mark.line + 1})")


def _plan_shards(chunks: list[str], chunk_size: int, soft_bytes: int) -> list[list[str]]:
    groups: list[list[str]] = []
    cur: list[str] = []
    cur_bytes = 0
    for c in chunks:
        b = len(c.encode("utf-8"))
        if cur and (len(cur) >= chunk_size or cur_bytes + b > soft_bytes):
            groups.append(cur)
            cur, cur_bytes = [], 0
        cur.append(c)
        cur_bytes += b
    if cur:
        groups.append(cur)
    return groups


def _write_shards(dst: Path, preamble: str, chunks: list[str], chunk_size: int,
                  soft_bytes: int = SOFT_SHARD_BYTES) -> list[Path]:
    _reject_yaml_references(preamble + "".join(chunks))
    dst.mkdir(parents=True, exist_ok=True)
    for old in shard_files(dst):
        old.unlink()
    groups = _plan_shards(chunks, chunk_size, soft_bytes) or [[]]
    written = []
    first = 1
    for gi, g in enumerate(groups):
        body = (preamble if gi == 0 else "") + "".join(g)
        f = dst / _part_name(first, chunk_size)
        size = len(body.encode("utf-8"))
        if size >= SHARD_BYTE_LIMIT:
            raise ValueError(f"{f.name}: {size} bytes is not below the {SHARD_BYTE_LIMIT}-byte shard limit")
        _write_atomic(f, body)
        written.append(f)
        first += len(g)
    write_manifest(dst, chunk_size=chunk_size)
    return written


def write_manifest(directory: Path, *, chunk_size: int | None = None) -> Path:
    """(Re)write ``manifest.yaml`` describing the shards currently on disk."""
    directory = Path(directory)
    mpath = directory / MANIFEST_NAME
    if chunk_size is None:
        chunk_size = read_manifest(directory).get("chunk_size", DEFAULT_CHUNK)
    shards = []
    total = 0
    for f in shard_files(directory):
        _, chunks = split_entry_chunks(f.read_text(encoding="utf-8"))
        ids = [i for i in (_entry_id(c) for c in chunks) if i]
        first_ord = int(_PART_RE.match(f.name).group(1))
        shards.append({"file": f.name, "first_ordinal": first_ord, "entries": len(chunks),
                       "first_id": ids[0] if ids else None, "last_id": ids[-1] if ids else None,
                       "bytes": f.stat().st_size})
        total += len(chunks)
    doc = {"schema": MANIFEST_SCHEMA, "chunk_size": chunk_size,
           "shard_byte_limit": SHARD_BYTE_LIMIT, "entry_count": total,
           "note": "Range shards of the research intake index; concatenating the parts in order "
                   "reproduces the former research/intake_index.yaml byte-for-byte. Read/write via "
                   "scripts/research/intake_index_io.py.",
           "shards": shards}
    _write_atomic(mpath, yaml.dump(doc, Dumper=NoAliasSafeDumper, sort_keys=False, allow_unicode=True, width=100))
    return mpath


def read_manifest(directory: Path) -> dict:
    mpath = Path(directory) / MANIFEST_NAME
    if not mpath.is_file():
        return {}
    return yaml.safe_load(mpath.read_text(encoding="utf-8")) or {}


def shard_monolithic_index(src_yaml: str | os.PathLike, dst_dir: str | os.PathLike,
                           chunk_size: int = DEFAULT_CHUNK,
                           soft_bytes: int = SOFT_SHARD_BYTES) -> list[Path]:
    """Split a monolithic index into range shards + manifest under ``dst_dir`` (src is left intact).

    A shard closes at ``chunk_size`` entries or before it would exceed ``soft_bytes``; a shard that
    still reaches the 15 MiB ceiling (a single giant entry) raises instead of being written.
    """
    text = Path(src_yaml).read_text(encoding="utf-8")
    pre, chunks = split_entry_chunks(text)
    return _write_shards(Path(dst_dir), pre, chunks, chunk_size, soft_bytes)


def write_index_text(path: str | os.PathLike | None, text: str) -> list[Path]:
    """Replace the whole index with ``text`` (full monolithic-form YAML), writing only changed files.

    Sharded: the existing shard boundaries are kept when the entry count per shard still lines up;
    otherwise the directory is re-sharded with the manifest's chunk size.
    """
    _reject_yaml_references(text)
    kind, p = resolve_index_location(path)
    if kind == MONOLITHIC:
        _write_atomic(p, text)
        return [p]
    pre, chunks = split_entry_chunks(text)
    files = shard_files(p)
    counts = [len(split_entry_chunks(f.read_text(encoding="utf-8"))[1]) for f in files]
    if sum(counts) != len(chunks):
        return _write_shards(p, pre, chunks, read_manifest(p).get("chunk_size", DEFAULT_CHUNK))
    changed = []
    at = 0
    for i, (f, n) in enumerate(zip(files, counts)):
        body = (pre if i == 0 else "") + "".join(chunks[at: at + n])
        at += n
        if len(body.encode("utf-8")) >= SHARD_BYTE_LIMIT:
            return _write_shards(p, pre, chunks, read_manifest(p).get("chunk_size", DEFAULT_CHUNK))
        if f.read_text(encoding="utf-8") != body:
            _write_atomic(f, body)
            changed.append(f)
    if changed:
        write_manifest(p)
    return changed


# ----------------------------------------------------------------------------------------------
# Ids, appends, targeted edits
# ----------------------------------------------------------------------------------------------

def iter_intake_ids(path: str | os.PathLike | None = None) -> Iterator[str]:
    """Top-level entry ids in order, read textually (no YAML parse)."""
    for f in index_files(path):
        with open(f, encoding="utf-8") as fh:
            for ln in fh:
                if ln.startswith(("- id:", "  id:")):
                    m = _ID_RE.match(ln)
                    if m:
                        yield m.group(1)


def next_intake_id(path: str | os.PathLike | None = None) -> str:
    """``intake-<max+1>`` over every entry (ids are never reused, so gaps are not filled)."""
    nums = [int(i.split("-", 1)[1]) for i in iter_intake_ids(path)]
    return f"intake-{(max(nums) + 1 if nums else 1):03d}"


def locate_entry_shard(path: str | os.PathLike | None, intake_id: str) -> Path | None:
    """The single file holding top-level entry ``intake_id`` (None if absent)."""
    pat = re.compile(r"^(?:- |  )id:\s*['\"]?" + re.escape(intake_id) + r"['\"]?\s*$")
    for f in index_files(path):
        with open(f, encoding="utf-8") as fh:
            if any(pat.match(ln) for ln in fh):
                return f
    return None


def append_entries_text(path: str | os.PathLike | None, yaml_text: str) -> list[Path]:
    """Append whole-entry YAML text (one or more top-level ``- id:`` items) to the index.

    Monolithic: appended to the file. Sharded: appended to the last shard; when it is full
    (``chunk_size`` entries) or would pass the soft byte cap, a new shard is rolled.
    Returns the files written.
    """
    if not yaml_text.strip():
        return []
    _reject_yaml_references(yaml_text)
    pre, chunks = split_entry_chunks(yaml_text)
    if pre.strip() and not pre.lstrip().startswith("#"):
        raise ValueError("append_entries_text expects top-level `- id:` list items")
    if pre and chunks:
        chunks[0] = pre + chunks[0]
    elif pre:
        chunks = [pre]
    kind, p = resolve_index_location(path)
    if kind == MONOLITHIC:
        cur = p.read_text(encoding="utf-8")
        _reject_yaml_references(cur)
        sep = "" if not cur or cur.endswith("\n") else "\n"
        _write_atomic(p, cur + sep + "".join(chunks) + ("" if chunks[-1].endswith("\n") else "\n"))
        return [p]
    chunk_size = read_manifest(p).get("chunk_size", DEFAULT_CHUNK)
    files = shard_files(p)
    touched: dict[Path, str] = {}
    if files:
        last = files[-1]
        cur_text = last.read_text(encoding="utf-8")
        _reject_yaml_references(cur_text)
        cur_n = len(split_entry_chunks(cur_text)[1])
        first_ord = int(_PART_RE.match(last.name).group(1))
    else:
        last, cur_text, cur_n, first_ord = p / _part_name(1, chunk_size), "", 0, 1
    for c in chunks:
        if not c.endswith("\n"):
            c += "\n"
        if cur_text and not cur_text.endswith("\n"):
            cur_text += "\n"
        if cur_n and (cur_n >= chunk_size or len((cur_text + c).encode("utf-8")) > SOFT_SHARD_BYTES):
            touched[last] = cur_text
            first_ord += cur_n
            last, cur_text, cur_n = p / _part_name(first_ord, chunk_size), "", 0
        cur_text += c
        cur_n += 1
    touched[last] = cur_text
    for f, body in touched.items():
        if len(body.encode("utf-8")) >= SHARD_BYTE_LIMIT:
            raise ValueError(f"{f.name}: append would reach the {SHARD_BYTE_LIMIT}-byte shard limit")
    for f, body in touched.items():
        _write_atomic(f, body)
    write_manifest(p, chunk_size=chunk_size)
    return list(touched)


_SHA_LINE = re.compile(r"^\s*(?:- )?quote_sha256:\s*['\"]?([^\s'\"]+)['\"]?\s*$")


def update_entry_anchor_marks(path: str | os.PathLike | None, findings: list[dict],
                              sha_for: Callable[[dict], str] | None = None) -> int:
    """Insert/replace ``anchor_mark`` after each finding's unique ``quote_sha256`` line, textually.

    The sha must occur exactly once across the whole index; only the shard(s) that own a target
    line are rewritten. Returns the number of marks written.
    """
    sha_for = sha_for or (lambda f: f.get("quote_sha256", ""))
    files = index_files(path)
    texts = {f: f.read_text(encoding="utf-8") for f in files}
    sha_hits: dict[str, list[tuple[Path, int]]] = {}
    split = {f: t.split("\n") for f, t in texts.items()}
    for f, lines in split.items():
        for k, ln in enumerate(lines):
            if "quote_sha256:" in ln:
                m = _SHA_LINE.match(ln)
                if m:
                    sha_hits.setdefault(m.group(1), []).append((f, k))
    targets: dict[Path, list[tuple[int, dict]]] = {}
    for fd in findings:
        hits = sha_hits.get(sha_for(fd), []) if fd.get("anchor_mark") else []
        if len(hits) == 1:
            targets.setdefault(hits[0][0], []).append((hits[0][1], fd["anchor_mark"]))
    n = 0
    changed = {}
    for f, tg in targets.items():
        lines = split[f]
        for at, mark in sorted(tg, key=lambda x: x[0], reverse=True):
            ln = lines[at]
            indent = len(ln) - len(ln.lstrip(" "))
            if ln.lstrip(" ").startswith("- "):
                indent += 2
            nxt = at + 1
            if nxt < len(lines) and lines[nxt].lstrip().startswith("anchor_mark:"):
                # A block-style mark has indented child lines; delete them with the key line.
                mark_indent = len(lines[nxt]) - len(lines[nxt].lstrip(" "))
                end = nxt + 1
                while end < len(lines) and lines[end].strip() and \
                        len(lines[end]) - len(lines[end].lstrip(" ")) > mark_indent:
                    end += 1
                del lines[nxt:end]
            raw = mark["source_raw_sha256"]
            lines.insert(at + 1, " " * indent + "anchor_mark: {verifier: %s, source_raw_sha256: %s, found: %s}" % (  # noqa: UP031
                mark["verifier"], raw if raw else "null", "true" if mark["found"] else "false"))
            n += 1
        new = "\n".join(lines)
        if new != texts[f]:
            _reject_yaml_references(new)
            changed[f] = new
    for f, body in changed.items():
        _write_atomic(f, body)
    if targets and len(files) > 1:
        write_manifest(files[0].parent)
    return n


# ----------------------------------------------------------------------------------------------
# Git refs (merged-truth readers such as scripts/vidya/sync.py)
# ----------------------------------------------------------------------------------------------

def read_index_bytes_at_ref(repo: str | os.PathLike, ref: str = "origin/main",
                            rel: str = "research/intake_index.yaml", timeout: int = 60) -> bytes:
    """Read the index at a git ref, scoping legacy anchors before concatenating shards.

    Without cross-shard anchor collisions, the original bytes are preserved for content digests.
    """
    import subprocess

    shard_rel = rel.removesuffix(".yaml")
    r = subprocess.run(["git", "ls-tree", "--name-only", f"{ref}:{shard_rel}"], check=False, cwd=repo,
                       capture_output=True, text=True, timeout=timeout)
    names = r.stdout.split() if r.returncode == 0 else []
    parts = sorted((int(m.group(1)), n) for n in names if (m := _PART_RE.match(n)))
    if parts:
        out = []
        for _, n in parts:
            s = subprocess.run(["git", "show", f"{ref}:{shard_rel}/{n}"], check=False, cwd=repo,
                               capture_output=True, timeout=timeout)
            if s.returncode != 0:
                raise RuntimeError(f"cannot read {ref}:{shard_rel}/{n}: {s.stderr.decode()[:200]}")
            out.append(s.stdout)
        return _join_shard_bytes(out)
    s = subprocess.run(["git", "show", f"{ref}:{rel}"], check=False, cwd=repo, capture_output=True, timeout=timeout)
    if s.returncode != 0:
        raise RuntimeError(f"cannot read {ref}:{rel} or {ref}:{shard_rel}/: {s.stderr.decode()[:200]}")
    return s.stdout
