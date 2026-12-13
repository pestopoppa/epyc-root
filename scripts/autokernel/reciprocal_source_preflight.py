#!/usr/bin/env python3
"""Check an isolated candidate checkout against its preserved source manifest.

This validates source bytes and the checkout's base, not a build or runtime.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path


def check_moat_wave64(text: str, *, bit_exact: bool = True,
                      build_flags: tuple[str, ...] = ()) -> list[dict]:
    """Conservative lexical screen, not a C++ parser or portability proof.

    No macro expansion, typedef resolution, dataflow or conditional evaluation.
    Intentional subwave operations also require review. Supply actual build
    flags explicitly; source identity cannot attest compiler options.
    """
    def blank(match):
        return re.sub(r'[^\n]', ' ', match[0])

    comments = re.sub(r'/\*.*?\*/|//[^\n]*', blank, text, flags=re.DOTALL)
    code = re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                  blank, text, flags=re.DOTALL)
    findings = []

    def emit(rule, offset, message):
        findings.append({'rule': rule, 'line': text.count('\n', 0, offset) + 1, 'message': message})

    narrow = r'(?:uint32_t|unsigned\s+int|unsigned(?!\s+(?:long|short|char)))'
    ballot = r'__ballot(?:_sync)?\s*\('
    patterns = [rf'\b{narrow}\s+\w+\s*=\s*[^;]*?{ballot}',
                rf'\(\s*{narrow}\s*\)\s*{ballot}',
                rf'static_cast\s*<\s*{narrow}\s*>\s*\(\s*{ballot}']
    for decl in re.finditer(rf'\b{narrow}\s+(\w+)\s*;', code):
        patterns.append(rf'\b{re.escape(decl[1])}\s*=\s*[^;]*?{ballot}')
    for pattern in patterns:
        for match in re.finditer(pattern, code):
            emit('ballot-truncation', match.start(), 'wave64 ballot requires 64-bit storage/casts')

    for match in re.finditer(r'\b(__shfl\w*)\s*\(', code):
        depth, args, last = 1, [], match.end()
        for i in range(match.end(), len(code)):
            char = code[i]
            if char in '([':
                depth += 1
            elif char in ')]':
                depth -= 1
            if (char == ',' and depth == 1) or depth == 0:
                args.append(code[last:i].strip())
                last = i + 1
            if depth == 0:
                break
        required = 4 if match[1].endswith('_sync') else 3
        if len(args) != required:
            continue
        width = args[-1]
        numbers = [int(n) for n in re.findall(r'\b(\d+)[uUlL]*\b', width)]
        if 'warpSize' in width or any(n <= 32 or n > 64 for n in numbers):
            emit('shuffle-width', match.start(), 'review subwave clamp, invalid width or warpSize assumption')

    for match in re.finditer(r'\b__shared__\b[^;]*;', code):
        if any(re.search(r'\b(?:32|warpSize)\b', dim)
               for dim in re.findall(r'\[([^]]*)\]', match[0])):
            emit('shared-lanes', match.start(), 'shared lane storage must accommodate wave64')

    defined = False
    for match in re.finditer(r'^[ \t]*#\s*(define|undef|include)\s+([^\n]+)', comments, re.MULTILINE):
        directive, value = match[1], match[2].strip()
        if directive == 'define' and re.match(r'__HIP_PLATFORM_AMD__(?:\s|$)', value):
            defined = True
        elif directive == 'undef' and value == '__HIP_PLATFORM_AMD__':
            defined = False
        elif directive == 'include' and re.match(r'[<"]hip/hip_runtime\.h[>"]', value) and not defined:
            emit('hip-platform-order', match.start(), 'define __HIP_PLATFORM_AMD__ before hip_runtime.h')

    if bit_exact:
        unsafe = r'(?<![\w-])(?:-ffp-contract\s*=\s*fast|-f(?:fast-math|unsafe-math-optimizations)|-Ofast)(?![\w-])'
        for match in re.finditer(unsafe, comments):
            emit('fp-contract', match.start(), 'unsafe FP option conflicts with bit-exact gate')
        pragma = r'^[ \t]*#\s*pragma\s+(?:(?:STDC|clang)\s+)?(?:fp_contract\s+(?:ON|FAST)|fp\s+contract\s*\(\s*(?:on|fast)\s*\))'
        for match in re.finditer(pragma, code, re.MULTILINE | re.IGNORECASE):
            emit('fp-contract', match.start(), 'contraction pragma requires bit-exact review')
        for flag in build_flags:
            if re.search(unsafe, flag):
                emit('fp-contract', 0, f'build flag conflicts with bit-exact gate: {flag}')
    return sorted(findings, key=lambda finding: (finding['line'], finding['rule']))


def _git(source: Path, *args: str) -> bytes:
    return subprocess.run(['git', '-C', str(source), *args], check=True,
                          capture_output=True).stdout


def verify_candidate_source(source: Path, manifest: Path, expected_manifest_sha256: str, *,
                            wave64: bool = False, bit_exact: bool = True,
                            build_flags: tuple[str, ...] = ()) -> dict:
    raw = manifest.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != expected_manifest_sha256:
        raise ValueError('manifest SHA-256 mismatch')
    data = json.loads(raw)
    if data.get('schema') != 'autokernel-candidate-source-v1':
        raise ValueError('unexpected manifest schema')
    head = _git(source, 'rev-parse', 'HEAD').decode().strip()
    if head != data['head_commit']:
        raise ValueError('base commit mismatch')
    base_tree = _git(source, 'rev-parse', 'HEAD^{tree}').decode().strip()
    if base_tree != data['base_tree']:
        raise ValueError('base tree mismatch')
    # Never follow a checkout symlink or permit paths outside the checkout.
    root = source.resolve(strict=True)
    seen = set()
    for item in data['files']:
        path = item['path']
        parts = Path(path).parts
        if not parts or Path(path).is_absolute() or any(p in ('.', '..') for p in parts) or path in seen:
            raise ValueError(f'invalid or duplicate path: {path!r}')
        seen.add(path)
        target = root.joinpath(*parts)
        if target.is_symlink() or not target.resolve(strict=True).is_relative_to(root):
            raise ValueError(f'symlink or escaping path: {path}')
        if not target.is_file():
            raise ValueError(f'not a regular file: {path}')
        h = hashlib.sha256()
        with target.open('rb') as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b''):
                h.update(chunk)
        if h.hexdigest() != item['sha256']:
            raise ValueError(f'file SHA-256 mismatch: {path}')
        actual_mode = '100755' if os.stat(target).st_mode & 0o111 else '100644'
        if actual_mode != item['mode']:
            raise ValueError(f'file mode mismatch: {path}')
    tracked = {os.fsdecode(p) for p in _git(source, 'ls-files', '-z').split(b'\0') if p}
    if tracked != seen:
        raise ValueError('tracked file set differs from manifest')
    if _git(source, 'ls-files', '--others', '--exclude-standard', '-z'):
        raise ValueError('untracked source files present')
    if _git(source, 'diff', '--cached', '--name-only', '-z'):
        raise ValueError('staged changes present')
    changed = {os.fsdecode(p) for p in _git(source, 'diff', '--name-only', '-z').split(b'\0') if p}
    if changed != set(data['changed_paths']):
        raise ValueError('changed paths differ from manifest')
    if wave64:
        findings = check_moat_wave64('', bit_exact=bit_exact, build_flags=build_flags)
        for path in sorted(seen):
            if Path(path).suffix.lower() in {'.cu', '.cuh', '.hip', '.h', '.hpp', '.c', '.cpp', '.cc'}:
                for finding in check_moat_wave64((root / path).read_text(), bit_exact=bit_exact):
                    findings.append({'path': path, **finding})
        if findings:
            raise ValueError('MOAT wave64 static gate: ' + json.dumps(findings, sort_keys=True))
    return {'status': 'PASS', 'source_files': len(seen), 'head': head,
            'manifest_sha256': digest, 'scope': 'source-only; no build or execution'}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--manifest', required=True, type=Path)
    parser.add_argument('--manifest-sha256', required=True)
    parser.add_argument('--wave64', action='store_true', help='enable conservative MOAT source gate')
    parser.add_argument('--allow-inexact', action='store_true', help='disable bit-exact FP screening')
    parser.add_argument('--build-flag', action='append', default=[])
    args = parser.parse_args()
    try:
        print(json.dumps(verify_candidate_source(args.source, args.manifest, args.manifest_sha256,
            wave64=args.wave64, bit_exact=not args.allow_inexact,
            build_flags=tuple(args.build_flag)), sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError, subprocess.CalledProcessError) as exc:
        print(json.dumps({'status': 'REFUSE', 'reason': str(exc)}), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
