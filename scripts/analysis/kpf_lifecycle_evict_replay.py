#!/usr/bin/env python3
"""Deterministic token-budget replay; this is a model, not server timing."""
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

POLICIES = ("baseline_lru", "core_app_rewrite_evict",
            "evolving_infra_subagent_reclaim", "combined_lifecycle_evict")
JOURNAL = Path('/mnt/raid0/llm/epyc-orchestrator/orchestration/autopilot_journal_1.jsonl')
OUTPUT = Path('docs/reports/kpf_lifecycle_evict_replay_20261215.json')


@dataclass
class Slot:
    owner: str
    tokens: tuple
    last: int
    active: bool = False
    branch: bool = False


class Replay:
    def __init__(self, policy, mode, capacity, slots=4):
        if policy not in POLICIES or mode not in ('whole', 'partial'):
            raise ValueError('unknown policy or erase mode')
        self.policy, self.mode, self.capacity, self.limit = policy, mode, capacity, slots
        self.slots = {}
        self.clock = self.prefill = self.hits = self.requests = self.cancellations = 0
        self.blocked_guards = self.erase_tokens = 0

    def erase(self, owner, keep=0):
        slot = self.slots.get(owner)
        if not slot:
            return False
        if slot.active or slot.branch:
            self.blocked_guards += 1
            return False
        keep = keep if self.mode == 'partial' else 0
        self.erase_tokens += len(slot.tokens) - keep
        slot.tokens = slot.tokens[:keep]
        if not slot.tokens:
            del self.slots[owner]
        return True

    def event(self, event):
        self.clock += 1
        kind, owner = event['kind'], event['owner']
        slot = self.slots.get(owner)
        if kind == 'rewrite':
            if self.policy in (POLICIES[1], POLICIES[3]) and slot:
                self.erase(owner, min(event['keep'], len(slot.tokens)))
            return
        if kind == 'finish':
            if slot:
                slot.active = False
                slot.branch = event.get('branch', False)
                if event.get('subagent') and self.policy in (POLICIES[2], POLICIES[3]):
                    self.erase(owner)
            return
        if kind == 'unbranch':
            if slot:
                slot.branch = False
            return
        if kind != 'start':
            raise ValueError(kind)
        tokens = tuple(event['tokens'])
        if slot and (slot.active or slot.branch):
            raise ValueError('owner already active or branch-owned')
        prefix = 0
        if slot:
            for a, b in zip(slot.tokens, tokens):
                if a != b:
                    break
                prefix += 1
        # Incoming request replaces its own old suffix; active slots are never victims.
        if slot:
            slot.tokens = slot.tokens[:prefix]
        while (sum(len(s.tokens) for s in self.slots.values()) + len(tokens) - prefix > self.capacity
               or (owner not in self.slots and len(self.slots) >= self.limit)):
            victims = [s for s in self.slots.values()
                       if not s.active and not s.branch and s.owner != owner]
            if not victims:
                raise ValueError('insufficient idle capacity')
            victim = min(victims, key=lambda s: (s.last, s.owner))
            # Capacity eviction is always whole slot, independently of suffix support.
            self.erase_tokens += len(victim.tokens)
            del self.slots[victim.owner]
        self.requests += 1
        self.hits += prefix > 0
        self.prefill += len(tokens) - prefix
        self.slots[owner] = Slot(owner, tokens, self.clock, True, event.get('branch', False))

    def run(self, events):
        for event in events:
            self.event(event)
        return {'re_prefill_tokens': self.prefill, 'requests': self.requests,
                'slot_hits': self.hits, 'slot_hit_rate': self.hits / self.requests if self.requests else 0,
                'active_slot_cancellations': self.cancellations,
                'guarded_erase_attempts': self.blocked_guards, 'erased_tokens': self.erase_tokens}


def verdict(baseline, candidate, cancellations):
    saving = 100 * (baseline - candidate) / baseline if baseline else 0
    return ('GO' if saving >= 15 and cancellations == 0 else 'DROP'), saving


def archived_parameters(path=JOURNAL):
    with path.open() as f:
        for line in f:
            row = json.loads(line)
            detail = row.get('eval_details') or {}
            count, concurrency = row.get('instruction_token_count'), detail.get('eval_concurrency')
            if isinstance(count, int) and count > 0 and isinstance(concurrency, int) and concurrency > 0:
                return {'trial_id': row['trial_id'], 'instruction_token_count': count,
                        'eval_concurrency': concurrency, 'line_sha256': hashlib.sha256(line.encode()).hexdigest()}
    raise ValueError('no usable archived journal row')


def workloads(params):
    # Token identities are explicit; the journal provides scale and concurrency only.
    n = params['instruction_token_count']
    common = tuple(range(n))
    def prompt(tag, extra):
        return common + tuple((tag, i) for i in range(extra))
    def start(owner, tokens):
        return {'kind': 'start', 'owner': owner, 'tokens': tokens}
    def finish(owner, **kw):
        return {'kind': 'finish', 'owner': owner, **kw}
    multi = []
    for i in range(5):
        multi += [start('main', prompt('main', 1000 + 500 * i)), finish('main')]
    compact = [start('main', prompt('old', 6000)), finish('main'),
               {'kind': 'rewrite', 'owner': 'main', 'keep': n},
               start('other', prompt('other', 5000)), finish('other'),
               start('main', prompt('new', 2000)), finish('main')]
    parallel = [start('main', prompt('main', 2000)), finish('main')]
    for i in range(params['eval_concurrency']):
        parallel.append(start(f'agent{i}', prompt(f'agent{i}', 2000)))
    for i in range(params['eval_concurrency']):
        parallel.append(finish(f'agent{i}', subagent=True))
    parallel += [start('main', prompt('main', 2500)), finish('main')]
    return {'multi_turn': multi, 'cm_compact_rewrite': compact, 'parallel_subagents': parallel}


def build_receipt(params):
    cases = workloads(params)
    capacity = 4 * (params['instruction_token_count'] + 2500)
    modes = {}
    for mode in ('whole', 'partial'):
        modes[mode] = {}
        for name, events in cases.items():
            results = {p: Replay(p, mode, capacity).run(events) for p in POLICIES}
            baseline = results[POLICIES[0]]['re_prefill_tokens']
            for result in results.values():
                _, reduction = verdict(baseline, result['re_prefill_tokens'], result['active_slot_cancellations'])
                result['re_prefill_reduction_pct'] = reduction
                result['ttft_reduction_pct_proxy'] = reduction
            modes[mode][name] = results
    totals = {}
    for mode in modes:
        totals[mode] = {}
        for p in POLICIES:
            rows = [modes[mode][case][p] for case in cases]
            totals[mode][p] = {'re_prefill_tokens': sum(r['re_prefill_tokens'] for r in rows),
                               'slot_hits': sum(r['slot_hits'] for r in rows),
                               'requests': sum(r['requests'] for r in rows),
                               'active_slot_cancellations': sum(r['active_slot_cancellations'] for r in rows)}
        baseline = totals[mode][POLICIES[0]]['re_prefill_tokens']
        for row in totals[mode].values():
            row['slot_hit_rate'] = row['slot_hits'] / row['requests']
            _, row['re_prefill_reduction_pct'] = verdict(baseline, row['re_prefill_tokens'], row['active_slot_cancellations'])
            row['ttft_reduction_pct_proxy'] = row['re_prefill_reduction_pct']
    selected = totals['whole'][POLICIES[3]]
    decision, saving = verdict(totals['whole'][POLICIES[0]]['re_prefill_tokens'], selected['re_prefill_tokens'], selected['active_slot_cancellations'])
    return {'trace_provenance': {'journal': str(JOURNAL), 'row': params,
            'limitations': 'Journal supplies instruction length and evaluation concurrency, not prompt tokens, lifecycle events, or workload frequencies; all three sequences and their equal weighting are synthetic.'},
            'model': {'slots': 4, 'shared_token_capacity': capacity, 'capacity_note': 'Synthetic shared KV budget, no queueing or server throughput model.',
                      'ttft_note': 'TTFT reduction is a prefill-token proportional proxy, not measured latency; fixed overhead and batching excluded.',
                      'server_semantics': 'Whole-slot erase clears prefix and can cancel active requests; partial suffix rm is capability-dependent and modeled as ideal. Both modes guard active and branch-owned slots.'},
            'workloads': modes, 'totals': totals,
            'whole_slot_erase_sensitivity': {'combined_whole_re_prefill_tokens': selected['re_prefill_tokens'],
              'combined_partial_re_prefill_tokens': totals['partial'][POLICIES[3]]['re_prefill_tokens']},
            'verdict': decision, 'justification': f'Combined whole-slot scenario saves {saving:.2f}% of prefill with {selected["active_slot_cancellations"]} cancellations; threshold is 15%. Synthetic replay is a screen, not production evidence.'}


def main():
    OUTPUT.write_text(json.dumps(build_receipt(archived_parameters()), indent=2, allow_nan=False) + '\n')


if __name__ == '__main__':
    main()
