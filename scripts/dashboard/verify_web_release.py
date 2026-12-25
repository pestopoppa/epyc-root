#!/usr/bin/env python3
"""Fail-closed pre-publication gates for epyc-web and the dashboard snapshot."""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
from pathlib import Path

from compile_web_catalog import (
    ROOT,
    check_no_unexplained_regression,
    load_manifest,
    validate_card,
)
from export_amd_ai_lab import build_public_catalog


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_catalog(catalog, manifest, eir_repo, baseline=None):
    """Validate an in-memory catalog; callers must additionally check site files."""
    forbidden = re.compile('|'.join(re.escape(t) for t in manifest['forbidden_prior_tokens']), re.I)
    duplicate = re.compile(r'(\([^()]+\))\s+\1')
    for key in ('kernel_policy', 'hardware_envelope', 'scoreboard'):
        text = json.dumps(catalog[key], ensure_ascii=False)
        require(not forbidden.search(text), f'G1 forbidden prior-release token in {key}')
        require(not duplicate.search(text), f'G1 duplicate parenthetical in {key}')
    for token in (manifest['release_id'], manifest['branch'], manifest['commit'], manifest['build']):
        require(token in catalog['kernel_policy'], f'G1 missing release identity {token}')
    production = catalog['tracks']['production']
    for key, value in {'id': manifest['release_id'], 'tag': manifest['branch'],
                       'commit': manifest['commit'], 'binary_id': manifest['build'].removeprefix('b')}.items():
        require(production[key] == value, f'G1 production track mismatch: {key}')
    roster = [c['id'] for c in catalog['scoreboard']]
    require(len(roster) == len(set(roster)) and set(roster) == {c['id'] for c in manifest['cards']},
            'G2 active card roster mismatch')
    for key in ('scoreboard', 'records'):
        text = json.dumps(catalog[key])
        require(not any(retired in text for retired in manifest['retired_card_ids']),
                f'G2 retired card in {key}')
    prior = {c['id']: c for c in baseline['scoreboard']} if baseline else {}
    for declaration in manifest['cards']:
        card = next(c for c in catalog['scoreboard'] if c['id'] == declaration['id'])
        try:
            validate_card(card, declaration, eir_repo, manifest)
        except (ValueError, KeyError) as exc:
            raise ValueError(f'G3 {card["id"]}: {exc}') from exc
        for target in [card, *card.get('quant_variants', [])]:
            headline = target.get('headline_value', card.get('headline_value'))
            require(isinstance(headline, str) and 0 < len(headline) <= 20,
                    f'G4 headline overflow: {card["id"]}')
        if card['id'] in prior:
            reason = declaration.get('allow_regression_reason')
            check_no_unexplained_regression(prior[card['id']], card, reason)
            old_variants = {v['id']: v for v in prior[card['id']].get('quant_variants', [])}
            for variant in card.get('quant_variants', []):
                if variant['id'] in old_variants:
                    check_no_unexplained_regression(old_variants[variant['id']], variant, reason)


def _resolve_taskset_cpus(cli_override: str | None = None) -> str:
    cpus = cli_override if cli_override is not None else os.environ.get(
        'WEB_RELEASE_TASKSET_CPUS', '22-23'
    )
    if not re.fullmatch(r'[0-9]+(?:-[0-9]+)?(?:,[0-9]+(?:-[0-9]+)?)*', cpus):
        raise ValueError(f'Invalid taskset CPU list: {cpus!r}')
    for entry in cpus.split(','):
        start, _, end = entry.partition('-')
        if not 22 <= int(start) <= int(end or start) <= 47:
            raise ValueError(f'Taskset CPUs must be ordered within 22-47: {entry!r}')
    return cpus


def verify_release(manifest, web_dir, root_dir, eir_repo, baseline=None, *, taskset_cpus=None):
    cpus = _resolve_taskset_cpus(taskset_cpus)
    web_dir, root_dir = Path(web_dir), Path(root_dir)
    snapshot = root_dir / 'dashboard/static/amd-ai-lab'
    web_bytes = (web_dir / 'data/catalog.json').read_bytes()
    root_bytes = (snapshot / 'data/catalog.json').read_bytes()
    require(web_bytes == root_bytes, 'G4 catalog byte parity failure')
    catalog = json.loads(web_bytes)
    validate_catalog(catalog, manifest, eir_repo, baseline)
    forbidden = re.compile('|'.join(re.escape(t) for t in manifest['forbidden_prior_tokens']), re.I)
    duplicate = re.compile(r'(\([^()]+\))\s+\1')
    for directory in (web_dir, snapshot):
        for name in ('index.html', 'README.md'):
            text = (directory / name).read_text()
            require(not forbidden.search(text), f'G1 forbidden prior-release token: {directory / name}')
            require(not duplicate.search(text), f'G1 duplicate parenthetical: {directory / name}')
        # Also pin child processes when invoked outside the standard pinned shell.
        subprocess.run(['nice', '-n', '19', 'taskset', '-c', cpus,
                        'node', '--check', str(directory / 'app.js')],
                       env={**os.environ, 'HIP_VISIBLE_DEVICES': '-1'}, check=True,
                       capture_output=True, text=True)
    for name in manifest['protected_static_files']:
        require((web_dir / name).is_file() and (snapshot / name).is_file(),
                f'G4 missing protected static file: {name}')
    scoreboard = json.loads((root_dir / 'data/serving_scoreboard.json').read_text())
    for key in ('hardware_envelope', 'rows'):
        text = json.dumps(scoreboard[key])
        require(not forbidden.search(text), f'G1 forbidden prior-release token: serving scoreboard {key}')
        require(not duplicate.search(text), f'G1 duplicate parenthetical: serving scoreboard {key}')
    require(build_public_catalog(scoreboard, catalog) == catalog, 'G4 lossy exporter round-trip')
    return [
        'G1 PASS: release identity, no stale tokens or duplicate parentheses',
        f'G2 PASS: exact {len(manifest["cards"])}-card roster; retired cards absent',
        'G3 PASS: committed receipt cells and drafter metadata agree',
        'G4 PASS: byte parity, lossless export, headlines, both node checks',
        'G5 PASS: baseline regressions explained' if baseline else 'G5 PASS: optional baseline not supplied',
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=ROOT / 'data/web_release_manifest.yaml')
    parser.add_argument('--web-dir', type=Path, required=True)
    parser.add_argument('--root-dir', type=Path, default=ROOT)
    parser.add_argument('--eir-repo', type=Path, required=True)
    parser.add_argument('--baseline-catalog', type=Path)
    parser.add_argument('--taskset-cpus', help='CPU list within 22-47 (default: WEB_RELEASE_TASKSET_CPUS or 22-23)')
    args = parser.parse_args()
    try:
        baseline = json.loads(args.baseline_catalog.read_text()) if args.baseline_catalog else None
        messages = verify_release(
            load_manifest(args.manifest), args.web_dir, args.root_dir, args.eir_repo, baseline,
            taskset_cpus=args.taskset_cpus,
        )
        print('\n'.join(messages))
        print('PASS: web release ready for publication')
        return 0
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
        print(f'FAIL: {exc}')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
