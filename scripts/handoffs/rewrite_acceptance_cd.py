#!/usr/bin/env python3
"""Remove a leading shared-checkout cd from brief acceptance scalars.

Pass explicit brief paths; files are changed only when the rewritten YAML remains
valid and the decoded acceptance is exactly the original with its prefix removed.
"""
import argparse
import re
from pathlib import Path

import yaml

PREFIX = re.compile(r"^cd\s+/(?:workspace/repos|mnt/raid0/llm)/[^\s;&|]+\s+&&\s+")
FIELD = re.compile(r"(?m)^(acceptance:[ \t]*)(['\"]?)(cd[ \t]+/(?:workspace/repos|mnt/raid0/llm)/[^\s;&|]+[ \t]+&&[ \t]+)")


def rewrite(text):
    if not text.startswith('---\n') or '\n---' not in text[4:]:
        raise ValueError('missing YAML front matter')
    end = text.index('\n---', 4)
    front = text[4:end]
    old = yaml.safe_load(front)
    if not isinstance(old, dict) or not isinstance(old.get('acceptance'), str):
        raise TypeError('missing string acceptance')
    expected = PREFIX.sub('', old['acceptance'], count=1)
    if expected == old['acceptance']:
        return text
    changed, count = FIELD.subn(r'\1\2', front, count=1)
    if count != 1:
        raise ValueError('unsupported acceptance representation')
    try:
        new = yaml.safe_load(changed)
    except yaml.YAMLError as exc:
        raise ValueError('rewritten acceptance is not valid YAML') from exc
    if not isinstance(new, dict) or new != {**old, 'acceptance': expected}:
        raise ValueError('rewriting would change other content')
    return text[:4] + changed + text[end:]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('briefs', nargs='+', type=Path)
    args = parser.parse_args()
    failures = 0
    for path in sorted(args.briefs):
        try:
            original = path.read_bytes().decode('utf-8')
            result = rewrite(original)
            if result != original:
                path.write_bytes(result.encode('utf-8'))
                print(path)
        except (OSError, UnicodeError, TypeError, ValueError, yaml.YAMLError) as exc:
            failures += 1
            print(f'{path}: {exc}')
    return bool(failures)


if __name__ == '__main__':
    raise SystemExit(main())
