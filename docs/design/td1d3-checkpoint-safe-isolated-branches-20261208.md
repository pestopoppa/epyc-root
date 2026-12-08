# TD-1d.3: checkpoint-safe isolated question branches over one shared state prefix

**STATUS: DESIGN NOTE ONLY — PROPOSED, NOT IMPLEMENTATION OR ACTIVATION APPROVAL (TD-1d.3)**

Date: 2026-12-08. Source row: `handoffs/active/routing-program.md` (TD-1d.3, RTG-09). No inference was run and no code
was changed for this note. Numbers quoted below are earlier measurements, not new ones.

## 1. Scope and non-goals

**In scope:** questions that are independent of each other and read the same state.

**Out of scope:**

- Dependent decisions. The host stages them: it decides, builds the next state or question, then opens a new group.
- A new cache system. This design reuses:
  - TD-31's prefix-stable order (fixed head, shared context, question last) and `prefill_metrics.py` rollup;
  - TD-29.M0a's server-reported `prompt_n` / `cache_n` / `prompt_ms`;
  - KPF-11..16 checkpoint-safe sequence sharing in llama-server (`checkpoint_at`, `--slot-fork-min-tokens`).
- An in-request `llama_memory_seq_cp` fan-out (the Kev `decision.cpp` shape), and any dependency on TD-19 choosing Kev.
- Production roles, production slot pinning, default changes, lock-scope changes (TD-1d.2b), multi-token choice
  handling (TD-1d.4), and `debias > 1` rotations.

### 1.1 Why the current code does not satisfy this

`run_typed_decisions_native_parallel` (`epyc-orchestrator/src/typed_decisions/native.py:1751`, parked and unwired):

- its shared prefix is `build_native_prompt` over **all** native-capable questions, so every read sees every sibling;
- only the cue differs between reads, and the default `ID_ONLY` cue is just `\n<id>: `;
- with `header=True`, sibling stems also appear before `STATE:`;
- `n_probs` is the maximum over the catalogue, so it depends on siblings;
- `warm_prefix` leaves a checkpoint at the end of that whole-catalogue prefix.

Its fan-out, `pin_slots` and telemetry scaffolding can inform a harness. Its prompt layout cannot be reused.

## 2. Branch prompt and sequence-sharing contract

### 2.1 Layout

```
trunk(state)      = HEAD ‖ "STATE:\n" ‖ neutralise_control_tokens(canonical state) ‖ "\n\n"
tail(question)    = "QUESTION SEQUENCE:\n" ‖ one block, numbered "1." ‖ answer cue
branch_prompt     = trunk ‖ tail
```

**HEAD** is the fixed instructions plus label definitions. It is a function of the pinned layout version only.
"Label definitions" here means definitions common to every question (for example, what each question kind means).
A question's own options, key legend and option descriptions belong in its tail.

**Tail** holds only that question's id, kind, text, candidates or `key = label` legend, descriptions and cue.

**Never in a branch:** sibling ids, stems, options, descriptions, counts, positions, answers or probabilities.
`header` is forced off. The block is always numbered `1.`.

Everything else that shapes a branch is derived from that question alone: key binding, grammar, `n_probs`, `n_tokens`.
The grammar admits one answer token, so `n_tokens=1`. Sampling settings and seed match the serial native path, including
`post_sampling_probs=True`.

The current `_NATIVE_INSTRUCTIONS` speaks of several numbered questions and a decoder-written cue. It may be kept byte
for byte or replaced by a one-question text. Either way the choice is frozen before the run, and all branch and
singleton arms use the same bytes. TD-31's ordering helper checks the JSON-lane markers (`QUESTION CATALOG:`), so the
native branch builder needs its own ordering test.

### 2.2 Checkpoint boundary

- The boundary is `B = len(tokenize(trunk))`, in tokens, with the pinned tokenizer and the same special-token handling
  as the request.
- Precondition for every branch: `tokenize(branch_prompt)[:B] == tokenize(trunk)`. If a token straddles the boundary,
  refuse the group. Do not move the boundary silently.
- One trunk request per group prefills the state with `checkpoint_at=[B]` and `cache_prompt=true`. Its cost is part of
  the group's cost.
- Branches then run on explicit sidecar slots (`id_slot`). They reuse the trunk through a same-slot checkpoint restore
  or a KPF cross-slot fork. Record which one happened.
- A branch checkpoint past `B` must never serve a sibling. Reuse for a sibling is exactly `B`: more means the prefixes
  were not what the contract says; less means the checkpoint was missed.

Why this is required: `qwen35moe` is hybrid-recurrent. Without a checkpoint at the prefix end, earlier back-to-back
reads reused 0 tokens (~450 ms each). With one, they reused 1105 (~128 ms each).

### 2.3 Fail-closed refusal (`unsupported != zero-cost`)

The path returns a typed `unavailable` result, with a reason and no decisions, when any of these holds:

| Condition | When checked |
| --- | --- |
| Binary or server lacks hybrid checkpoint / `checkpoint_at` / required fork support | capability probe, before the group |
| Fork flag off, or `B` below `--slot-fork-min-tokens`, where cross-slot forking is required | before the group |
| Token boundary precondition fails | before the group |
| Expected slot capacity or checkpoint missing (evicted) | trunk or branch receipt |
| `prompt_n` or `cache_n` absent | branch receipt (unknown stays `None`, never 0) |
| Observed reuse differs from `B` | branch receipt |

The capability probe is a real two-request trunk/branch check on the target server; a version string or flag listing
is not enough. A server that ignores an unknown `checkpoint_at` field must fail the probe.

There is no silent fall-back to cold prefill or to catalogue scoring. A refused or invalid group stays in the
denominator as unavailable. It contributes no latency, no saving and no correctness credit. Its raw reply is retained
for diagnosis.

### 2.4 Prerequisites to verify before building

- TD-29.M0a is still open for a live sidecar receipt showing non-null counts.
- TD-31's `cache_n > 0` receipt is still inference-gated.
- KPF-11..16 were forward-ported and gated on experimental branches. Confirm that the pinned sidecar binary contains
  them. The MI210 27B fork result does not establish behaviour for another model, device or build.
- Confirm that the orchestrator can send `checkpoint_at` and `id_slot` and read back fork length (`n_fork_tokens`).
  This was not checked for this note.

## 3. Experimental comparison protocol (future inference window)

**Arms**, all on one pinned experimental champion sidecar:

| Arm | Prompt | Cache |
| --- | --- | --- |
| C: cold sequential singletons (reference) | `trunk ‖ tail`, one request per question | `cache_prompt=false`; assert `cache_n=0` |
| S: current serial native scoring | `run_typed_decisions_native`, whole catalogue | one declared, frozen policy |
| I: isolated-prefix branches | `trunk ‖ tail` | section 2 |

**Freeze and hash before the first call:** model, binary, server flags, device, threads, `np`, context, tokenizer,
layout version, prompts, catalogues, state families, readout and candidate bindings, cue style, `n_probs`, cache
policy, submission concurrency, the typed-screen gate, and the analysis script.

**Data:** held-out catalogues and state families, not used to choose the layout or cue. Span question kinds, catalogue
sizes and state lengths. State N in groups and families before the run.

**Order:** interleaved paired repeats with arm order rotated or counterbalanced within each case. Reset or isolate
cache state between arms so that none inherits another's prefix. The sidecar is otherwise idle.

**Concurrency:** the primary comparison submits serially, because `inference_lock` serializes in-process calls
(TD-1d.2b). A concurrent variant is a separate, labelled arm and cannot rescue a failed primary.

**Retain per case and repeat:** raw replies, per-candidate probabilities, decisions, abstentions, typed failures and
refusals, `prompt_n`, `cache_n`, `prompt_ms`, fork length, slot id, per-request time, and whole-call wall time.
Wall time for I includes probe-independent group overhead: tokenization, the trunk request and every branch.
Report `rollup_by_kind` output per arm.

**Controls:**

- *Numerical floor:* A/A repeats of arm C on the same backend and shapes, measured separately from the A/I comparison.
- *Sibling mutation:* for a fixed state and target question, add, remove, reorder and edit siblings, including
  adversarial sibling text. Also run the target's branch after different predecessors and on different slots.
- *Positive control:* a one-token change to the state must change the trunk hash and must not hit the old checkpoint.

**Futility look** at no later than N/2: stop if section 4 gate 1 or 2 has already failed, if branches are mostly
unavailable, or if the saving cannot reach a positive interval.

Register write-side capture under `VB-RI-OPS-WIRE` before any decision-bearing run. Champion-sidecar and resource
gates apply.

## 4. Quantitative acceptance and kill gates

All four must pass. Thresholds and statistics are fixed before outputs are seen.

| # | Gate | Pass | Kill |
| --- | --- | --- | --- |
| 1 | Singleton equivalence (I vs C) | For every paired case, max per-candidate absolute probability difference is within the floor measured by C-vs-C; a decision or abstention flip only where C itself flips or the margin is inside that floor | Any excursion beyond the floor |
| 2 | Sibling-mutation invariance | Target branch prompt, grammar and request parameters are byte-identical under every mutation; outputs stay within the floor | Any byte difference, or any output beyond the floor |
| 3 | Correctness | Zero regression under the existing typed screen's predeclared gate, against both C and S, on the full denominator | Any regression the gate counts, including via added failures or unavailables |
| 4 | Cost | 95% CI of paired whole-call wall-time saving, I against S, lies strictly above zero (bootstrap clustered by state family) | CI includes or falls below zero |

Notes:

- The floor statistic (proposed: the maximum over C-vs-C pairs, per question kind) is declared before the run and is
  never widened afterwards. A floor of zero means exact equality.
- This note did not identify the typed screen's gate by path. Name and hash it before the run; do not write a new one
  to fit the results.
- I against C is also reported, but beating cold singletons alone does not pass gate 4.
- Latency is reported by catalogue size and state length. A small catalogue or short state may lose, because the
  current serial path prefills once. A subgroup win found afterwards is a new hypothesis, not a pass.
- S sees siblings and I does not, so S-vs-I disagreement is expected. It is judged by gate 3, not by equivalence.

Passing allows a follow-on proposal only. Implementation beyond the experimental harness and any production
activation need separate approval. A kill leaves the parked path unwired and the current native scoring unchanged.
