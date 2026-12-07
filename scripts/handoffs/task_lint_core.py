#!/usr/bin/env python3
"""task_lint.py — score handoff checkbox tasks against the executability rubric (ws58, 2026-11-02).

Usage:
  task_lint.py FILE.md [...]            lint open tasks in working-tree handoff files (exit 1 if any FAIL)
  task_lint.py --audit MANIFEST.json    score every open task in the backlog-refactor manifest at its
                                        pinned sha; writes refinements JSON + stats JSON next to it
  --json                                machine-readable output for FILE mode

Rubric fields (see task-readiness-audit-20261102.md):
  a deliverable/done-criterion  b class inferable  c inference identity (model, quant/build, metric,
  rule, region, estimate, inputs)  d prereqs named as IDs  e size (one turn / one row)
  f no dangling refs  g owner handoff/track  h no hidden operator decision
"""
import json, os, re, subprocess, sys, collections

WS = '/workspace'
REPOS = {'': os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'repos/epyc-orchestrator/': WS + '/repos/epyc-orchestrator',
         'repos/epyc-inference-research/': WS + '/repos/epyc-inference-research'}
RETIRED = [r'data/stt-cs8-public-20261030', r'data/openmementos', r'backups/episodic-leak-20260917',
           r'Qwen2\.5-Coder-32B[-_A-Za-z0-9.]*Q4_K_M', r'/mnt/raid0/llm/tmp/(?:wt|worktree)[^\s`]*',
           r'\.claude/worktrees/[^\s`]+']

# Handoff standard C7 (operator decision 1): ONLY `[ ]` / `[x]` are boxes. The retired `[~] [>] [!]` markers are
# reported as LEGACY-MARKER (LEGACY_MARKER below; counted, never dispatchable) and rewritten by handoff_migrate.
CHECKBOX = re.compile(r'^(\s*)[-*] \[( |x|X)\]\s?(.*)$')
LEGACY_MARKER = re.compile(r'^(\s*)[-*] \[([~>!])\]\s?(.*)$')
TID = re.compile(r'\b(?:[A-Z][A-Z0-9]{1,8}-[A-Z]?\d{1,4}[a-z]?|[A-Z]{1,2}\d{1,3}[a-z]?)\b')
DONE = re.compile(r'done[- ]when|done:|DoD|deliverable|acceptance|accept(?:ed)? (?:if|when)|exit criteri|'
                  r'result_path|→\s*`|->\s*`|output:|produces?\b|writes?\b|commit(?:s|ted)?\b|land(?:s|ed)?\b|'
                  r'publish|record(?:s|ed)?\b|file[sd]?\b|tick when|closes? when|PASS|keep if|verdict|'
                  r'add(?:s)?\b|creat|implement|fix|wire|delete|remove|rename|move|update', re.I)
ASSESS_ONLY = re.compile(r'^\W*(?:\*\*[^*]+\*\*\W*)?(?:assess|evaluate|investigate|consider|explore|review|'
                         r'look into|think about|study|understand|scope|survey|decide whether)\b', re.I)
INFER = re.compile(r'llama-bench|\bbench(?:mark)?(?:ed|ing)?\b|\bA/B\b|\bsweep\b|\bppl\b|perplexit|'
                   r't/s\b|tok/s|tokens?/s|\bdecode (?:A/B|t/s|at depth)|rowflow|launcher|'
                   r'CPU[- ]quarter|whole[- ]host|on (?:the )?(?:GPU|MI210)|\bsmoke\b|\bn ?= ?\d{2,}|\bpass@|'
                   r'(?:scored|eval) run|\barms?\b.{0,40}\bvs\b|run .{0,30}(?:suite|harness)', re.I)
OPER = re.compile(r'operator (?:to |must |should |will )?(?:decid|approv|choos|ratif|sign|confirm|pick|select|rule)|'
                  r'ask (?:the )?operator|NEEDS-OPERATOR|operator(?:\'s)? (?:call|decision|ruling|sign-?off|approval)|'
                  r'awaiting operator|pending operator|operator-gated|needs operator|operator ratif|'
                  r'operator[- ]review|operator .{0,30}decision|decide whether|choose between|implement or procure|'
                  r'\bor\b .{0,40}\bwhichever the operator', re.I)
EXTERNAL = re.compile(r'upstream (?:merge|release|PR)|waiting (?:on|for) (?:upstream|vendor|release|the 2nd GPU|second GPU)|'
                      r'post-2nd-GPU|after .{0,30}(?:released|ships)|blocked-external|hardware arriv', re.I)
PROSE_PREREQ = re.compile(r'\b(?:if validated|only if|until then|deferred|parked|after|once|requires?|depends? on|blocked (?:on|by)|prereq\w*|gated? (?:on|by)|'
                          r'needs? .{0,20}first|when .{0,40} (?:lands|is done|completes))\b', re.I)
SUB = {
    'model': re.compile(r'Qwen|gemma|DS41|Q38FN|GLM|Llama|MiniMax|Mistral|DeepSeek|Phi|\b\d{1,3}(?:\.\d)?B\b|'
                        r'architect|worker|coder|frontdoor|drafter|whisper|qwentts|\bmodel\b', re.I),
    'quant_build': re.compile(r'\bI?Q\d_\w+|IQ\d|bf16|\bf16|Q8_0|MXFP4|v10|v11|champion|production|experimental|'
                              r'\b[0-9a-f]{9,40}\b|build|kernel', re.I),
    'metric': re.compile(r't/s|tok/s|tokens?/s|accuracy|ppl|perplex|pass@|latency|alpha|acceptance rate|'
                         r'TTFT|WER|score|throughput|speedup|%|\bms\b|RSS|VRAM', re.I),
    'rule': re.compile(r'decision[_ ]rule|keep if|reject if|≥|>=|<=|≤|threshold|floor|gate|PASS|FAIL|'
                       r'win if|beats?|no regression|within \d|CI\b|significan', re.I),
    'region': re.compile(r'quarter|whole[- ]host|GPU|MI210|NUMA|node ?\d|cpu_shape|\bQ[0-3]\b|96 threads|CPU-only', re.I),
    'estimate': re.compile(r'estimate_s|\best\b|~?\d+(?:\.\d+)?\s?(?:min|minutes|h|hours|hrs|s|sec)\b|ETA', re.I),
}
PATHRE = re.compile(r'`([^`\s]+)`')
PATH_OK = re.compile(r'^(?:/|\.{0,2}/?[\w.-]+/)[\w./@+-]*[\w/]$')


def git_tree(root, ref='origin/main'):
    try:
        out = subprocess.run(['git', '-C', root, 'ls-tree', '-r', '--name-only', '-t', ref],
                             capture_output=True, text=True, timeout=120).stdout
        return set(out.split('\n'))
    except Exception:
        return set()


_TREES = None


def trees():
    global _TREES
    if _TREES is None:
        _TREES = {k: git_tree(v) for k, v in REPOS.items()}
    return _TREES


def path_exists(p):
    if any(c in p for c in '<>*{}$|') or '...' in p or p.startswith('http'):
        return None  # placeholder / pattern -> not checkable
    p = p.split(':')[0].split('#')[0].rstrip('/')
    if not p or '/' not in p:
        return None
    if p.startswith('/'):
        if os.path.exists(p):
            return True
        if p.startswith('/workspace/'):
            rel = p[len('/workspace/'):]
        elif p.startswith('/mnt/raid0/llm/'):
            rel = None
        else:
            return None if not p.startswith('/mnt') else False
        if rel is None:
            return False
        p = rel
    for pre, base in REPOS.items():
        cand = p[len(pre):] if pre and p.startswith(pre) else p
        if cand in trees()[pre] or os.path.exists(os.path.join(base, cand)):
            return True
    for base in (WS + '/repos/epyc-orchestrator', WS + '/repos/epyc-inference-research', '/mnt/raid0/llm',
                 '/mnt/raid0/llm/llama.cpp', '/mnt/raid0/llm/llama.cpp-experimental', '/mnt/raid0/llm/whisper.cpp',
                 '/mnt/raid0/llm/qwentts.cpp'):
        if os.path.exists(os.path.join(base, p)):
            return True
    # bare filenames with a dir that is clearly not a repo path (e.g. module.attr) -> uncheckable
    if not re.search(r'\.(md|py|sh|json|jsonl|yaml|yml|toml|txt|tsv|csv|gguf|log|html|cpp|c|h|cu|hip)$|/$', p) \
            and not p.split('/')[0] in ('data', 'scripts', 'docs', 'handoffs', 'artifacts', 'benchmarks',
                                         'wiki', 'agents', 'src', 'measurement', 'research', 'models', 'backups'):
        return None
    return False


# THE box-id regex (handoff standard §2.2; Fable review S2, 2026-11-19), shared by task_lint, box_index,
# index_state and backlog_row_check. The id is the FIRST token inside the leading bold span, delimited by a space,
# `—`, `:`, `(` or the closing `**`, with optional leading decorative non-ASCII symbols (`❄`, `★★`, `☆`, emoji, `•`; stripped before matching): `**KPF-18.3 — text**`, `**AKX-ALL-5 (C1): …**`,
# `**KPF-17: tests.**`, `**B5**`. The token must carry a digit or a hyphen, so a bold English word is never an id.
BODY_ID = re.compile(r'^\*\*\s*(?:[^\x00-\x7f\w]+\s*)*([A-Za-z0-9][A-Za-z0-9._-]*?)\.?(?=\*\*|\s|—|–|:|\()')
HEAD_PREFIX = re.compile(r'^\s*(?:[-*+]|\d+[.)]) \[[ xX~>!]\]\s*')


def body_id(body):
    """Box id from the text AFTER the checkbox marker, or None."""
    m = BODY_ID.match((body or '').strip())
    if not m:
        return None
    tok = m.group(1).rstrip('.-')
    return tok if tok and re.search(r'[\d-]', tok) and not tok.startswith('-') else None


_ID_SHAPE = re.compile(r'^[A-Z][A-Z0-9]*(?:\d[a-z])?(?:[-_.][A-Za-z0-9]+)*$')   # E3b / SC84a / KPF-26.1h are IDs


def suspect_id(bid):
    """True when an extracted head id does not look like a box ID (a title word such as "Sub-quarter" or a plain
    number such as "1"). An ID is an UPPER-CASE-led token of letters, digits, dots and hyphens carrying at least one
    hyphen OR one digit: `B5`, `KPF-18.3`, and digit-free `VB-TASKFLOW-BRIEF-WIRE` are all valid IDs. A suspect box
    gets one via `handoff_box.py assign-id`; a valid one is never renamed."""
    return bool(bid) and not (_ID_SHAPE.match(bid) and re.search(r'[\d-]', bid))


_BOLD_HEAD = re.compile(r'^\*\*(.*?)\*\*')


def head_has_valid_id(line):
    """True when ANY token of the line's leading bold span has a valid ID shape (so assign-id must not rename it)."""
    m = HEAD_PREFIX.match(line or '')
    if not m:
        return False
    b = _BOLD_HEAD.match(line[m.end():].strip())
    if not b:
        return False
    return any(t and not suspect_id(t) for t in (x.strip('.:,;()\u2744\u2014\u2013') for x in b.group(1).split()))


def head_id(line):
    """Box id from a full checkbox line, or None."""
    m = HEAD_PREFIX.match(line or '')
    return body_id(line[m.end():]) if m else None


def own_block(lines, i):
    """checkbox line i plus ITS OWN continuation lines — nested checkbox descendants and their continuations
    excluded. Returns (text, line_numbers_0based)."""
    m = CHECKBOX.match(lines[i])
    ind = len(m.group(1)) if m else 0
    out, nums, j, skip = [lines[i]], [i], i + 1, None
    while j < len(lines):
        l = lines[j]
        if not l.strip():
            break
        cm = CHECKBOX.match(l)
        lind = len(l) - len(l.lstrip())
        if l.lstrip().startswith('#') or (cm and len(cm.group(1)) <= ind):
            break
        if not cm and lind <= ind and not l.startswith(' '):
            break
        if cm:
            skip = len(cm.group(1))
        elif skip is not None and lind > skip:
            pass
        else:
            skip = None
            out.append(l); nums.append(j)
        j += 1
    return '\n'.join(out), nums


def fenced_lines(lines):
    """Set of 0-based line numbers inside ``` / ~~~ fences (fence lines included)."""
    out, fence = set(), None
    for i, l in enumerate(lines):
        f = re.match(r'^\s*(```+|~~~+)', l)
        if f:
            mark = f.group(1)[0]
            out.add(i)
            fence = mark if fence is None else (None if fence == mark else fence)
        elif fence is not None:
            out.add(i)
    return out


def block(lines, i):
    """checkbox line i plus its continuation (deeper-indented, non-checkbox) lines."""
    m = CHECKBOX.match(lines[i])
    ind = len(m.group(1)) if m else 0
    out, j, children = [lines[i]], i + 1, 0
    while j < len(lines):
        l = lines[j]
        if not l.strip():
            break
        cm = CHECKBOX.match(l)
        if l.lstrip().startswith('#') or (cm and len(cm.group(1)) <= ind):
            break
        if cm:
            children += 1
        elif len(l) - len(l.lstrip()) <= ind and not l.startswith(' '):
            break
        out.append(l)
        j += 1
    return '\n'.join(out), children


def section_context(lines, i, radius=60):
    lo = i
    while lo > 0 and not lines[lo].startswith('#'):
        lo -= 1
    hi = i + 1
    while hi < len(lines) and not lines[hi].startswith('#') and hi - i < radius:
        hi += 1
    return lo, hi


# Rule d false-positive guards (AutoKernel report 2026-11-20). A match is NOT a prose prerequisite when it is:
#  - `after [the] <ISO date>`: a past/calendar reference, testable, not prose (RKA-A3B48-D-REMEASURE);
#  - `only if` + a comparator (>= 3%, < 5, ~2x): a decision rule inside the deliverable (GDN-VERIFY-BASE);
#  - `prerequisite` used as a noun after a determiner ("the v2 prerequisite settlement") (AKU-06l4);
#  - `after round N` / `stop-on-answer after ...`: stop rules; `no longer gated on X`: lifted prerequisite;
#  - `when ... lands/completes` inside a tick/close/done-when clause: the box's own completion condition
#    (AK-TRIM-OR-SPLIT-SMALL-20261119).
_FP_AFTER_DATE = re.compile(r'after\s+(?:the\s+)?\d{4}-\d{2}-\d{2}', re.I)
_FP_ONLY_IF_CMP = re.compile(r'only if\s*(?:the\s+)?operator\b|only if\s*(?:the\s+\S+\s+(?:is|are)\s+)?[<>=~\u2265\u2264]', re.I)
_FP_PREREQ_NOUN = re.compile(r'(?:the|its|their|a|an|this|that|these|v\d+)\s+(?:\w+\s+)?prereq\w*\s+(?!is\b|are\b|must\b|not\b|:)[a-z]', re.I)
_FP_COMPLETION = re.compile(r'\b(?:tick|ticks|closes?|done|complete[sd]?|finished)\b', re.I)
# Handoff-standard way to state a prerequisite without rewording the identity line: a continuation line
# `· gate: <BOX-ID>[, <BOX-ID>...]` (or `gate:` bare) naming the prerequisite box(es). `gate: none` does not count.
_GATE_LINE = re.compile(r'^\s*(?:[-*\u00b7]\s*)?\u00b7?\s*gate:\s*(\S.*?)\s*$', re.I | re.M)
# Same id grammar as task_lint.GATE_REF (`[A-Za-z][A-Za-z0-9._#-]*`), hyphenated: a digit is NOT required
# (AK-SERVING-LONGCTX-DECODE-ONLY).
_GATE_ID = re.compile(r'[A-Za-z][A-Za-z0-9._]*(?:-[A-Za-z0-9._#]+)+')
# A digit-free hyphenated all-caps id (>= 3 segments) is a box id for the TID-proximity check too.
TID_NODIGIT = re.compile(r'\b[A-Z][A-Z]+(?:-[A-Z][A-Z]+){2,}\b')
# STRUCTURAL rule d: an explicit dependency declaration (`· gate: <anything>` incl. `gate: none`, or `· class: <x>`)
# is authoritative - the owner declared the box's dependencies, prose elsewhere is just prose.
_DECL = re.compile(r'(?:^|\u00b7)\s*(?:\u2744\s*)?(?:gate|class)\s*:', re.I | re.M)
_NOTE_LINE = re.compile(r'^\s*(?:[-*\u00b7]\s*)*(?:\d{4}-\d{2}-\d{2}|(?:rule|stop|decision)\s*:|\*\*?(?:rule|stop|decision)\b)', re.I)


# `· units: ...` / `· done when: ...` / `· model: ...` continuation lines are box SPEC fields, not prerequisite prose.
_FIELD_LINE = re.compile(r'^\s*(?:[-*]\s*)?\u00b7\s*(?:\u2744\s*)?[A-Za-z][\w -]{0,24}:')


def has_declaration(t):
    return bool(_DECL.search(t))


def scan_text(t):
    """First line + non-note continuation lines (dated notes / history and rule:/stop:/decision: lines are not scanned)."""
    ls = t.split('\n')
    out = [ls[0]]
    for l in ls[1:]:
        if CHECKBOX.match(l) or LEGACY_MARKER.match(l):   # a nested child box owns its own prose (and its own lint)
            break
        if _NOTE_LINE.match(l) or _FIELD_LINE.match(l):
            continue
        out.append(l)
    return '\n'.join(out)


def GATE_LINE_OK(t):
    for m in _GATE_LINE.finditer(t):
        v = m.group(1)
        if v.lower().startswith('none'):
            continue
        if _GATE_ID.search(v):
            return True
    return False


_FP_ONCE_COUNT = re.compile(r'(?:exactly|only|run|runs|ran|at most|than|just|read|measured)[\s-]+once\b|once\s*(?:[;.,)\]:]|$|per\b|each\b|on\b|in\b|at\b|for\b|with\b|more\b|then\b|before\b|and\b|or\b)', re.I | re.M)
_FP_ONLY_IF_RULE = re.compile(r'only if\b[^.;\n]{0,80}?(?:at least|>=|\u2265|break-?even|[<>]\s*\d|\d\s*%|exceeds?|beats?|improves? by|within\b)', re.I)
_FP_RULE_OR_AUTH = re.compile(r'\s*(?:[^.;\n]{0,40}?(?:at least|>=|\u2265|break-?even)|(?:the |a |its |their |normal |selected-work |original |full |pinned |explicit |fresh )*(?:[\w/-]+\s+){0,3}?(?:authori(?:[sz]\w*|ty|ties)|approvals?|admission|operator|digests?|receipts?|credentials?|permission|grants?|ratif\w*|sign-?off))', re.I)
_AFTER_EVENT = re.compile(r'\b(?:lands?|landed|completes?|completed|ships?|shipped|merged?|promot\w*|finish\w*|done|released?|ratif\w*|signs?|signed|published|resolved|available|ready|retrain\w*|rebuild\w*|reload\w*|restart\w*|cutover|freeze|unblock\w*)\b', re.I)
_FP_NEGATED = re.compile(r"(?:no longer|not|never|n't|nothing|no)\s+(?:\w+\s+)?$", re.I)
_FP_STOP_RULE = re.compile(r'stop[- ]on[- ](?:answer|futility)\s+$|stop(?:s|ping)?\s+$', re.I)


def _is_fp(t, m):
    w = m.group(0).lower()
    if _FP_NEGATED.search(t[max(0, m.start() - 20):m.start()]):   # "no longer gated on X": the prerequisite is lifted
        return True
    if w == 'after':
        if _FP_STOP_RULE.search(t[max(0, m.start() - 24):m.start()]) or re.match(r'after\s+(?:round|rounds|run|runs|cell|cells)\s+\d', t[m.start():m.start() + 24], re.I):
            return True                                           # a stop rule ("stop-on-answer after round 4"), not a wait
        if _FP_AFTER_DATE.match(t, m.start()):
            return True
        # `after` is a wait only when its clause names a completion event / authority; algorithm and history prose is not.
        clause = re.split(r'[.;\n]', t[m.end():m.end() + 120], 1)[0]
        return not _AFTER_EVENT.search(clause)
    if w == 'only if':
        return bool(_FP_ONLY_IF_CMP.match(t, m.start())) or bool(_FP_ONLY_IF_RULE.match(t, m.start()))
    if w.startswith('prereq'):
        if re.search(r'(?:model|build|model/build|input|data)\s+prereq\w*\s*:$', t[max(0, m.start() - 20):m.end() + 1], re.I):
            return True        # an inputs label naming what the box itself builds
        if re.match(r'prereq\w*\s+(?:from|of|for|in)\b', t[m.start():m.start() + 24], re.I):
            return True
        return bool(_FP_PREREQ_NOUN.search(t[max(0, m.start() - 40):m.end() + 30]))
    if w.startswith('when'):
        sent = t[:m.start()]
        sent = sent[max(sent.rfind('. '), sent.rfind('\n')) + 1:]
        return bool(_FP_COMPLETION.search(sent))
    if w == 'until then':
        return True        # a consequence clause ("until then X is not backed"): the end condition is stated in the same sentence
    if w == 'once' and re.match(r'once\s+(?:its|their|the|a)\s+[\w-]+\s+(?:is|are|has|have)\s+\d', t[m.start():m.start() + 60], re.I):
        return True        # algorithm prose ("once its timing is 512 rounds old")
    if w == 'once':
        sent = t[:m.start()]
        sent = sent[sent.rfind('. ') + 1:]
        if re.search(r'\b(?:moves?|changes?|raises?|lowers?|becomes?|grows?|shifts?)\b', sent, re.I):
            return True    # descriptive state-change sentence ("moves the ceiling ... once the package lands"), not a wait
        return bool(_FP_ONCE_COUNT.search(t[max(0, m.start() - 14):m.end() + 12])) or bool(re.match(r'once\s+(?:the\s+)?operator\b', t[m.start():m.start() + 24], re.I))
    if w in ('parked', 'deferred'):
        return bool(re.match(r'\s*(?:\d{4}-|\(|with\b|by\b|:|reason)', t[m.end():m.end() + 14], re.I))
    if w.startswith('requires') or w == 'require' or w.startswith('need') or w.startswith('depend'):
        return bool(_FP_RULE_OR_AUTH.match(t, m.end()))
    return False


def _is_fp_legacy(t, m):
    w = m.group(0).lower()
    if _FP_NEGATED.search(t[max(0, m.start() - 20):m.start()]):   # "no longer gated on X": the prerequisite is lifted
        return True
    if w == 'after':
        if _FP_STOP_RULE.search(t[max(0, m.start() - 24):m.start()]) or re.match(r'after\s+(?:round|rounds|run|runs|cell|cells)\s+\d', t[m.start():m.start() + 24], re.I):
            return True                                           # a stop rule ("stop-on-answer after round 4"), not a wait
        return bool(_FP_AFTER_DATE.match(t, m.start()))
    if w == 'only if':
        return bool(_FP_ONLY_IF_CMP.match(t, m.start()))
    if w.startswith('prereq'):
        return bool(_FP_PREREQ_NOUN.search(t[max(0, m.start() - 40):m.end() + 30]))
    if w.startswith('when'):
        sent = t[:m.start()]
        sent = sent[max(sent.rfind('. '), sent.rfind('\n')) + 1:]
        return bool(_FP_COMPLETION.search(sent))
    return False


def legacy_masked(t):
    """Monotonicity guard: the pre-structural rule (first non-FP match, TID within 160 chars) is kept as a mask, so the
    structural rule can only ever REMOVE rule-d flags relative to the old behaviour, never add new ones."""
    for m in PROSE_PREREQ.finditer(t):
        if not _is_fp_legacy(t, m):
            return bool(TID.search(t[m.start():m.start() + 160]))
    return True


def prose_prereq(t):
    """First PROSE_PREREQ match that is not a known false-positive pattern (see guards above), else None."""
    for m in PROSE_PREREQ.finditer(t):
        if not _is_fp(t, m):
            return m
    return None


def score(text, children=0, owner=True, nested=False):
    t = text
    f = {}
    first = CHECKBOX.match(t.split('\n')[0])
    body = first.group(3) if first else t
    is_inf = bool(INFER.search(t))
    is_op = bool(OPER.search(t))
    is_ext = bool(EXTERNAL.search(t))
    explicit = re.search(r'\[(non-inference|inference|operator-decision|blocked-external)\]', t)
    cls = explicit.group(1) if explicit else ('operator-decision' if is_op and not is_inf else
                                             'blocked-external' if is_ext else
                                             'inference' if is_inf else 'non-inference')
    # a
    f['a'] = (len(body.strip(' *')) < 12 and not children) or not bool(DONE.search(t)) or (bool(ASSESS_ONLY.search(body)) and not re.search(
        r'done[- ]when|deliverable|acceptance|→|->|result_path|verdict', t, re.I))
    # b: class ambiguous (signals for >1 class, no explicit tag)
    f['b'] = (not explicit) and (is_inf + is_op + is_ext) >= 2
    # c
    miss = []
    if cls == 'inference':
        miss = [k for k, rx in SUB.items() if not rx.search(t)]
    f['c'] = bool(miss)
    # d
    pm = None if has_declaration(t) else prose_prereq(scan_text(t))
    f['d'] = bool(pm) and not legacy_masked(t) and not TID.search(pm.string[max(0, pm.start() - 120):pm.start() + 160]) \
        and not TID_NODIGIT.search(pm.string[max(0, pm.start() - 120):pm.start() + 160]) and not GATE_LINE_OK(t)
    # e
    steps = len(re.findall(r'(?:^|\s)\(?(?:\d{1,2}|[a-h])[).]\s', t)) + len(re.findall(r'; then|, then', t))
    f['e'] = len(t) > 1500 or children > 6 or steps >= 6 or bool(re.search(r'\(ongoing\)|\[too-big|~?\d+ days|split across', t, re.I))
    # f
    dang = []
    for rx in RETIRED:
        for mm in re.finditer(rx, t):
            dang.append(mm.group(0))
    for p in PATHRE.findall(t):
        if PATH_OK.match(p) and path_exists(p) is False:
            dang.append(p)
    f['f'] = bool(dang)
    f['g'] = not owner
    f['h'] = is_op  # operator-decision class also routes to the operator queue, never to a worker
    return cls, f, sorted(set(dang)), miss, (pm.string[pm.start():pm.start() + 120] if f['d'] else None)


def lint_file(path, as_json=False):
    lines = open(path, encoding='utf-8', errors='replace').read().split('\n')
    res = []
    for i, l in enumerate(lines):
        m = CHECKBOX.match(l)
        if not m or m.group(2) != ' ':
            continue
        txt, ch = block(lines, i)
        cls, f, dang, miss, pre = score(txt, ch)
        fails = [k for k, v in f.items() if v]
        res.append({'line': i + 1, 'class': cls, 'fails': fails, 'dangling': dang, 'missing_c': miss})
    if as_json:
        print(json.dumps({'file': path, 'tasks': res}, indent=1))
    else:
        for r in res:
            if r['fails']:
                print(f"{path}:{r['line']}: FAIL {','.join(r['fails'])} [{r['class']}]"
                      + (f" dangling={r['dangling']}" if r['dangling'] else '')
                      + (f" c-missing={r['missing_c']}" if r['missing_c'] else ''))
        n = len(res); ok = sum(1 for r in res if not r['fails'])
        print(f"{path}: {ok}/{n} open tasks executable as-is")
    return all(not r['fails'] for r in res)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--audit':
        import task_audit  # noqa: driver lives beside this file
        task_audit.main(a[1])
        sys.exit(0)
    js = '--json' in a
    ok = all([lint_file(p, js) for p in a if p != '--json'])
    sys.exit(0 if ok else 1)
