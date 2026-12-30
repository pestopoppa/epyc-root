#!/usr/bin/env python3
"""Git-backed verbatim operator rulings ledger (gbasin/rulings pattern, MIT).

One Markdown file per ruling in docs/governance/rulings/, YAML frontmatter holds the record. The operator's exact
words (`verbatim`), the `question` and `options_shown` are IMMUTABLE after the adding commit; a changed decision is a
NEW ruling that `supersedes` the old one. CLI: rulings_ledger.py check|resolve|show [paths/ids]."""
import hashlib
import json
import os
import re
import subprocess
import sys

RULING_ID_RE = re.compile(r'RULING-\d{8}-\d{3}')
STATUSES = ('active', 'superseded', 'revoked')
REQUIRED = ('id', 'date', 'status', 'question', 'options_shown', 'verbatim', 'source_pointer')
DEFAULT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                           'docs', 'governance', 'rulings')


def canonical_sha256(rec):
    """sha256 over canonical JSON of verbatim + question + options_shown (the immutable block)."""
    blob = json.dumps({'verbatim': str(rec.get('verbatim', '')).strip(), 'question': str(rec.get('question', '')).strip(),
                       'options_shown': [str(o).strip() for o in (rec.get('options_shown') or [])]},
                      sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode('utf-8')).hexdigest()


def parse_text(text):
    import yaml
    m = re.match(r'\A---\n(.*?)\n---\n?(.*)\Z', text, re.DOTALL)
    if not m:
        raise ValueError('missing YAML frontmatter')
    rec = yaml.safe_load(m.group(1))
    if not isinstance(rec, dict):
        raise TypeError('frontmatter is not a mapping')
    rec['_body'] = m.group(2)
    return rec


def load_ruling(path):
    with open(path, encoding='utf-8') as f:
        rec = parse_text(f.read())
    rec['_path'] = str(path)
    return rec


def validate_ruling(rec):
    """List of error strings (empty = valid)."""
    errs = [f'missing required field: {k}' for k in REQUIRED if rec.get(k) in (None, '', [])]
    rid = str(rec.get('id', ''))
    if rid and not re.fullmatch(RULING_ID_RE.pattern, rid):
        errs.append(f'bad id {rid!r} (want RULING-YYYYMMDD-NNN)')
    if rec.get('status') and rec['status'] not in STATUSES:
        errs.append(f'bad status {rec["status"]!r} (want {"|".join(STATUSES)})')
    if 'options_shown' in rec and rec['options_shown'] and not isinstance(rec['options_shown'], list):
        errs.append('options_shown must be a list')
    sup = rec.get('supersedes')
    if sup is not None and not isinstance(sup, list):
        errs.append('supersedes must be a list or null')
    elif sup and rid in [str(s) for s in sup]:
        errs.append('supersedes itself')
    if rec.get('content_sha256') and rec['content_sha256'] != canonical_sha256(rec):
        errs.append('content_sha256 does not match canonical verbatim+question+options_shown')
    return errs


def load_ledger(rulings_dir=DEFAULT_DIR):
    """{id: record} for every RULING-*.md; unparsable files get an '_error' record keyed by filename."""
    out = {}
    if not os.path.isdir(rulings_dir):
        return out
    for fn in sorted(os.listdir(rulings_dir)):
        if not (fn.startswith('RULING-') and fn.endswith('.md')):
            continue
        p = os.path.join(rulings_dir, fn)
        try:
            rec = load_ruling(p)
            out[str(rec.get('id', fn[:-3]))] = rec
        except Exception as e:  # noqa: BLE001
            out[fn[:-3]] = {'id': fn[:-3], '_path': p, '_error': str(e)}
    return out


def find_supersedes_cycle(ledger):
    """First cycle (list of ids) in the supersedes graph, else None."""
    state = {}
    def visit(i, stack):
        state[i] = 1
        for s in (ledger.get(i, {}).get('supersedes') or []):
            s = str(s)
            if state.get(s) == 1:
                return stack[stack.index(s):] + [s] if s in stack else [i, s]
            if s in ledger and s not in state:
                c = visit(s, stack + [s])
                if c: return c
        state[i] = 2
    for i in ledger:
        if i not in state:
            c = visit(i, [i])
            if c: return c
    return None


def validate_ledger(ledger):
    errs = []
    for i, rec in ledger.items():
        if '_error' in rec:
            errs.append(f'{i}: unparsable: {rec["_error"]}'); continue
        errs += [f'{i}: {e}' for e in validate_ruling(rec)]
        errs += [f'{i}: supersedes unknown ruling {s}' for s in (rec.get('supersedes') or []) if str(s) not in ledger]
        fn = os.path.basename(rec.get('_path', ''))
        if fn and fn != f'{rec.get("id")}.md':
            errs.append(f'{i}: filename {fn} does not match id')
    cyc = find_supersedes_cycle(ledger)
    if cyc:
        errs.append('supersedes cycle: ' + ' -> '.join(cyc))
    return errs


def find_citations(text):
    """Ordered unique RULING-YYYYMMDD-NNN ids cited in text."""
    return list(dict.fromkeys(RULING_ID_RE.findall(text or '')))


def resolve_citations(text, ledger):
    """(resolved {id: record}, unresolved [id])."""
    ids = find_citations(text)
    return {i: ledger[i] for i in ids if i in ledger and '_error' not in ledger[i]}, [i for i in ids if i not in ledger]


def _git(repo_root, *args):
    return subprocess.run(['git', '-C', str(repo_root), *args], capture_output=True, text=True, timeout=60, check=False)


def verify_ruling_git_integrity(ruling_path, repo_root):
    """(status, detail). status: 'ok' | 'untracked' (not committed yet: nothing to compare) | 'mutated' | 'error'.
    Compares the canonical hash of verbatim+question+options_shown at the ADDING commit with the working file."""
    rel = os.path.relpath(os.path.abspath(ruling_path), os.path.abspath(repo_root))
    r = _git(repo_root, 'log', '--diff-filter=A', '--follow', '--format=%H', '--', rel)
    shas = [s for s in r.stdout.split() if s]
    if r.returncode != 0 and 'does not have any commits' in r.stderr:
        return 'untracked', 'repository has no commits yet'
    if r.returncode != 0:
        return 'error', r.stderr.strip()[:200]
    if not shas:
        return 'untracked', 'no adding commit (new/staged file)'
    add = shas[-1]
    show = _git(repo_root, 'show', f'{add}:{rel}')
    if show.returncode != 0:
        return 'error', f'cannot read {rel} at {add[:9]}'
    try:
        old = parse_text(show.stdout)
        cur = load_ruling(ruling_path)
    except Exception as e:  # noqa: BLE001
        return 'error', str(e)
    if canonical_sha256(old) != canonical_sha256(cur):
        return 'mutated', f'verbatim/question/options_shown changed since adding commit {add[:9]}'
    return 'ok', f'matches adding commit {add[:9]}'


def check_all(rulings_dir=DEFAULT_DIR, repo_root=None):
    ledger = load_ledger(rulings_dir)
    errs = validate_ledger(ledger)
    if repo_root:
        for i, rec in ledger.items():
            if '_error' in rec: continue
            st, d = verify_ruling_git_integrity(rec['_path'], repo_root)
            if st in ('mutated', 'error'):
                errs.append(f'{i}: git integrity {st}: {d}')
    return errs


def main(argv):
    if not argv or argv[0] not in ('check', 'resolve', 'show'):
        print(__doc__); return 2
    cmd, rest = argv[0], argv[1:]
    d = next((a.split('=', 1)[1] for a in rest if a.startswith('--dir=')), DEFAULT_DIR)
    rest = [a for a in rest if not a.startswith('--dir=')]
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if cmd == 'check':
        errs = check_all(d, repo)
        print('\n'.join(errs) or f'rulings ok ({len(load_ledger(d))})'); return 1 if errs else 0
    ledger = load_ledger(d)
    if cmd == 'show':
        for i in rest:
            r = ledger.get(i)
            print(json.dumps({k: v for k, v in (r or {}).items() if k != '_body'}, indent=1, default=str) if r else f'{i}: NOT FOUND')
        return 0
    bad = 0
    for p in rest:
        with open(p, encoding='utf-8') as f:
            _, unres = resolve_citations(f.read(), ledger)
        for u in unres: print(f'{p}: unresolved {u}'); bad = 1
    return bad


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
