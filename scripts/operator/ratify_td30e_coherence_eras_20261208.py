#!/usr/bin/env python3
"""Review or operator-ratify the two TD-30e coherence instrument eras."""
import argparse
import difflib
import sys
from datetime import UTC, datetime
from pathlib import Path

import yaml

TARGET = Path('/mnt/raid0/llm/epyc-orchestrator/orchestration/instrument_eras.yaml')
TOKEN = 'RATIFY-TD30E-COHERENCE-ERAS-20261208'
MARKER = 'known_dead_instrument_items:'
CLS_COMMIT = 'db31f6fb34935aa1b4da274cf29741c921024969'
CLS_FROM = '2026-11-01T09:26:18Z'
GATE_COMMIT = 'e95a9d2e25c3eeedc7a6f997e608d9bd338cbc31'


class UniqueLoader(yaml.SafeLoader):
    """Reject duplicate mapping keys instead of silently discarding them."""


def mapping(loader, node, deep=False):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise ValueError(f'duplicate YAML key: {key}')
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)


def proposed(timestamp):
    return f'''  - id: OC1-coherence-gate-v1
    from: "{timestamp}"
    scope: output_coherence
    note: >
      Shared paired coherence gate (epyc-inference-research scripts/lib/coherence_gate @ {GATE_COMMIT};
      schema epyc.coherence_gate.v1, degeneracy.v2, answer-graders.v1) replaces the INF-70 classifier
      (inf70-degeneracy.v1 = tmp/inf70/agents/gdn-rowexact/classify.py == epyc-root
      scripts/inf70/harness1/classify.py, lib_gpublock.classify, ~15 client copies) in every gate
      that adopts it. One verdict per item (PASS | REGRESSION | BOTH_BAD | NEEDS_REVIEW) with the
      deciding tier (0 paired byte-identity, 1 ground truth + degeneracy.v2 paired, 2 injected judge);
      gate PASS | FAIL | INCOMPLETE, and INCOMPLETE is never PASS.
      PRE-BOUNDARY DEFECTS: INF-70 chat-path labels were computed on synthetic ids
      (tokens=list(range(n))), so uniq/top/run were vacuous and only words/ascii could fire.
      v1's `uniq < 0.35` is length-insensitive: every >= 1000-token reasoning trace is SALAD. And
      lib_gpublock read chat "stop" on 1-4-token answers as EARLY-EOS.
      RECONCILIATION: PAIRED byte-identity evidence retro-certifies, because tier 0 is unchanged.
      Absolute v1 labels (COHERENT/SALAD) are demote-to-prior as coherence evidence. They are
      re-scored by tail replay from banked full text (`python -m coherence_gate`, with the run's
      tokenizer or declared --text-only), never regenerated. Rows without stored full text
      (Q38-T7 20261004T025247Z phase B/C) cannot be replayed and stay priors.
      Post-boundary records are era-labelled by `schema` == epyc.coherence_gate.v1.

  - id: CLS1
    from: "{CLS_FROM}"
    scope: inf70_chat_coherence_label
    note: >
      INF-70 HARNESS-1 per-prompt `verdict` (scripts/inf70/harness1/client.py -> classify.py).
      Boundary is root commit {CLS_COMMIT}. Before this boundary every chat-path client passed
      tokens=list(range(npred)): uniq == 1, top == 1/n, run == 1, so the SALAD rules uniq/top/run
      were vacuous and only words<0.25n / ascii<0.85 could fire; EARLY-EOS could not fire (chat
      finish_reason is never "eos"). Pre-boundary labels (rows with no `classifier` field;
      SC75 sidecars with extra.coherence_classifier absent or "inf70-classify.v1|synthetic-ids...")
      are retire-view as output evidence: cite the arm's paired sha256 identity instead.
      Recomputed 2026-10-04 over 403 rows files: 8,046 COHERENT / 1,608 SHORT / 0 SALAD, so no
      decision rested on a uniq-only SALAD. Post-boundary rows carry classifier
      "inf70-classify.v1.1" with real ids (token_source response|retokenized), v1 rules otherwise
      unchanged and refused above n=256; superseded by the shared coherence_gate library
      (degeneracy.v2) when the client is switched. Audit: /mnt/raid0/llm/tmp/q38t7-rescore/AUDIT.md;
      rectification: /mnt/raid0/llm/tmp/classifier-rectify/RECTIFY.md.

'''


def parse(text):
    doc = yaml.load(text, Loader=UniqueLoader)
    if not isinstance(doc, dict) or not isinstance(doc.get('eras'), list):
        raise TypeError('registry must contain an eras list')
    ids = []
    for row in doc['eras']:
        if not isinstance(row, dict) or not isinstance(row.get('id'), str) or not row['id']:
            raise ValueError('each era must have a nonempty string id')
        ids.append(row['id'])
    if len(ids) != len(set(ids)):
        raise ValueError('duplicate era IDs')
    return doc


def prepare(original, timestamp):
    before = parse(original)
    if any(row['id'] in {'OC1-coherence-gate-v1', 'CLS1'} for row in before['eras']):
        raise ValueError('proposed era already exists; refusing duplicate apply')
    if original.count('\n' + MARKER) != 1:
        raise ValueError('registry footer anchor must occur exactly once')
    addition = proposed(timestamp)
    updated = original.replace('\n' + MARKER, '\n' + addition + MARKER, 1)
    after = parse(updated)
    rows = after['eras'][-2:]
    for row, era_id, scope, start in zip(
        rows, ('OC1-coherence-gate-v1', 'CLS1'),
        ('output_coherence', 'inf70_chat_coherence_label'), (timestamp, CLS_FROM), strict=True,
    ):
        if (set(row) != {'id', 'from', 'scope', 'note'} or row['id'] != era_id
                or row['scope'] != scope or row['from'] != start
                or not isinstance(row['note'], str) or not row['note'].strip()):
            raise ValueError(f'invalid proposed era schema: {era_id}')
    if after['eras'][:-2] != before['eras'] or any(
        after.get(key) != value for key, value in before.items() if key != 'eras'
    ):
        raise ValueError('existing registry changed')
    return updated


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', type=Path, default=TARGET)
    parser.add_argument('--validate-only', action='store_true')
    args = parser.parse_args(argv)
    if not args.validate_only and not sys.stdin.isatty():
        raise ValueError('apply requires the operator terminal')
    original = args.target.read_text(encoding='utf-8')
    timestamp = datetime.now(UTC).isoformat(timespec='seconds').replace('+00:00', 'Z')
    updated = prepare(original, timestamp)
    sys.stdout.writelines(difflib.unified_diff(
        original.splitlines(keepends=True), updated.splitlines(keepends=True),
        fromfile=str(args.target), tofile=str(args.target),
    ))
    if args.validate_only:
        return
    if input(f'Type {TOKEN} to ratify: ') != TOKEN:
        raise ValueError('confirmation token did not match')
    if args.target.read_text(encoding='utf-8') != original:
        raise ValueError('target changed since review')
    args.target.write_text(updated, encoding='utf-8')
    print(f'Ratified both eras in {args.target}')


if __name__ == '__main__':
    try:
        main()
    except (OSError, TypeError, ValueError, yaml.YAMLError, EOFError) as exc:
        raise SystemExit(f'REFUSED: {exc}') from None
