#!/usr/bin/env python3
"""Stage C formatting proposals. Dry run by default; --apply writes only the scratch copy.

Normalize explicitly labeled acceptance and gate fields. Keep completion prose, model
and experiment requirements intact. Move explicitly delimited historical receipts to
adjacent prose only when that alone clears size and the rubric remains otherwise
identical. Ambiguous clauses and missing substantive fields require owner review.
"""
import argparse
import difflib
import json
import re
import sys
from collections import Counter
from pathlib import Path

SCRATCH = Path('/tmp/hs-stage-c-dryrun')
INLINE = re.compile(r'(?<=\S)(?:[.;][ \t]+|[ \t]+(?:[·—][ \t]+)?)(?:done[- ]when|acceptance(?: criteria)?|exit criteria):[ \t]+', re.IGNORECASE)
CONTINUATION = re.compile(r'^( +)(?:[-*·] +)?(?:done[- ]when|acceptance(?: criteria)?|exit criteria):[ \t]+(\S.*)$', re.IGNORECASE)
GATE = re.compile(r'^( +)(?:[-*] +)?gate: +(none|[A-Z][A-Z0-9._#-]*(?: *, *[A-Z][A-Z0-9._#-]*)*) *$', re.IGNORECASE)
# A receipt starts with an author-supplied past-tense description. Exclude
# active work, forecasts, instructions and all structured fields from this move.
RECEIPT = re.compile(r'^ +[-*] 20\d\d-\d\d-\d\d (?:tool built and tested|implementation landed|completed offline|landed in|committed as)\b', re.IGNORECASE)
# Reviewed outcome statements already present verbatim in the backlog. Keep
# the box's descriptive first sentence and expose the same outcome as a field.
REVIEWED_OUTCOMES = {
    'One AITER issue drafted with semantic mapping, architecture support census and MI210 evidence, naming the exact maintainer/hardware dependency.',
    'Reusable evidence package and independent review complete, including production-era discipline and license review.',
}
ACTIVE = re.compile(r'\b(?:pending|remain\w*|requires?|must|should|next|until|needs?|await\w*|TODO|open|gate|stop|futility|supersed\w*)\b|\[ \]|·', re.IGNORECASE)

def propose(block, children, lint):
    lines = block.split('\n')
    own = lint.own_block(block)
    if children or own != block or lint.L1.fenced_lines(lines):
        return block, ''
    old = lint.score2(block)
    fields = lint.parse_fields(block)
    indent = ' ' * (len(lines[0]) - len(lines[0].lstrip()) + 6)
    if 'done when' not in fields:
        matches = [(i, CONTINUATION.fullmatch(line)) for i,line in enumerate(lines[1:], 1)]
        matches = [(i,m) for i,m in matches if m]
        inline = list(INLINE.finditer(lines[0]))
        if len(matches) == 1 and not inline:
            i, match = matches[0]
            lines[i] = f'{match[1]}· done when: {match[2]}'
        elif len(inline) == 1 and not matches:
            match = inline[0]
            head, value = lines[0][:match.start()], lines[0][match.end():]
            # Do not split quoted Markdown, field bundles, owner/triage metadata,
            # or a wrapped paragraph whose continuation could move into a field.
            if (value and len(lines) == 1 and head.count('`') % 2 == 0
                    and head.count('**') % 2 == 0 and not re.search(r'[·\[\]<>]|_\(', value)
                    and head.count('(') == head.count(')') and head.count('"') % 2 == 0):
                punctuation = match[0][0] if match[0][0] in '.;' else ''
                lines[:] = [head + punctuation, indent + '· done when: ' + value]
    if 'gate' not in fields:
        gates = [(i,GATE.fullmatch(line)) for i,line in enumerate(lines[1:], 1)]
        gates = [(i,m) for i,m in gates if m]
        if len(gates) == 1:
            i, match = gates[0]
            values = [value.strip() for value in match[2].split(',')]
            if (len(values) == 1 and values[0].lower() == 'none') or all(
                    lint.L1.TID.fullmatch(value) or lint.L1.TID_NODIGIT.fullmatch(value) for value in values):
                lines[i] = f'{match[1]}· gate: {match[2]}'
    if old['fails'] == ['a'] and not fields:
        head = re.fullmatch(r'(- \[ \] \[non-inference\]) (.+)', lines[0])
        if head:
            for outcome in sorted(REVIEWED_OUTCOMES):
                if head[2] == outcome or head[2].startswith(outcome + ' '):
                    lines.insert(1, indent + '· done when: ' + outcome)
                    break
    candidate = '\n'.join(lines)
    if old['fails'] == ['e'] and len(lines) > 1 and RECEIPT.match(lines[-1]) and not ACTIVE.search(lines[-1]):
        compact = '\n'.join(lines[:-1])
        if lint.score2(compact)['fails'] == []:
            candidate = compact + '\n\n' + lines[-1]
    result = lint.score2(candidate.split('\n\n',1)[0])
    if (result['class'] != old['class'] or result['decision_kind'] != old['decision_kind']
            or result['tags'] != old['tags'] or result['missing_c'] != old['missing_c']
            or result['dangling'] != old['dangling'] or set(result['fails']) - set(old['fails'])):
        return block, ''
    return candidate, 'pass' if old['fails'] and not result['fails'] else 'format'

def plan(path, lint):
    original = path.read_bytes().decode('utf-8')
    if '\r' in original:
        raise ValueError(f'Unsupported newline style in {path}')
    lines = original.split('\n')
    edits = []
    for line, block, children in lint.boxes(path):
        changed, kind = propose(block, children, lint)
        if changed != block:
            edits.append((line, block, changed, kind))
    for line, block, changed, _ in reversed(edits):
        start = line - 1
        end = start + len(block.split('\n'))
        assert '\n'.join(lines[start:end]) == block
        lines[start:end] = changed.split('\n')
    updated = '\n'.join(lines)
    return original, updated, edits

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, type=Path)
    parser.add_argument('--target', type=Path, default=SCRATCH)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    target = args.target.resolve(strict=True)
    if args.apply and (args.target.is_symlink() or target != SCRATCH or (target/'.git').exists()):
        parser.error('--apply is restricted to the disposable /tmp/hs-stage-c-dryrun copy')
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(args.repo.resolve()/'scripts/handoffs'))
    import task_lint as lint
    counts = Counter()
    plans = []
    for path in sorted(target.rglob('*.md')):
        if path.is_symlink() or not path.resolve().is_relative_to(target) or path.stat().st_nlink != 1:
            parser.error(f'Unsafe input path {path}')
        old, new, edits = plan(path, lint)
        if edits:
            plans.append((path, old, new))
        for line, _, _, kind in edits:
            counts[kind] += 1
            print(f'{kind}: {path.relative_to(target)}:{line}', file=sys.stderr)
    for path, old, new in plans:
        name = str(path.relative_to(target))
        if args.apply:
            if path.read_bytes() != old.encode('utf-8'):
                raise RuntimeError(f'Input changed during planning: {path}')
            path.write_bytes(new.encode('utf-8'))
        else:
            sys.stdout.writelines(difflib.unified_diff(old.splitlines(keepends=True),
                new.splitlines(keepends=True), 'a/'+name, 'b/'+name))
    print(json.dumps({'files': len(plans), 'edits': sum(counts.values()), 'new_passes': counts['pass']}), file=sys.stderr)

if __name__ == '__main__':
    main()
