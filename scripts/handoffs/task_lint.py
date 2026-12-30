#!/usr/bin/env python3
"""task_lint_v2 — three modes over handoff checkboxes. Regex classification is ADVISORY; an explicit [class] tag or an
execution-type validation against the deliverable wins.

  task_lint_v2.py report   FILE.md ...     every finding, exit 0 always (advisory)
  task_lint_v2.py migrate  FILE.md ...     per-fold gate: a failed a/d/f/h field is OK when the box carries NEEDS-OWNER /
                                           NEEDS-OPERATOR / NEEDS-DECOMPOSITION; NEEDS-OPERATOR is never itself a failure;
                                           an already-issued authorization is not an operator decision; exit 1 only on
                                           an UNTAGGED failure
  task_lint_v2.py dispatch FILE.md ... [--json]  report rubric + handoff-standard §2.2 box grammar (parsed fields, state,
                                           g-* grammar fails only on boxes that use the `· field:` grammar); exit 0
  task_lint_v2.py diff [--base=REF] [--mode=default|warn|enforce|off]  diff-scoped gate on OPEN boxes the staged (or REF) diff
                                           touches: rule a FAILS, rule f WARNS (operator decision 5); $HANDOFF_BOX_GATE overrides
  task_lint_v2.py publish  FILE.md:LINE   rowflow publish gate for ONE box (operator 2026-11-03: relaxed). REFUSES (exit 1) only when
                                           the box names no model/build identity (check c: model, quant_build) or states no
                                           stop rule (check s). Everything else (NEEDS-*, pending choice, non-inference
                                           payload, roll-up, prose prerequisite, standing hold, metric/rule/region/estimate
                                           fields) prints as WARN and is recorded in the row's publish record.
Changes vs task_lint.py (2026-11-02 second-pass review §1): (i) execution-type validator — the deliverable decides, not a
metric mention (scorer/build/wire/implement/audit/replay/read-only => non-inference even if 't/s' appears; measure/run/
compare/A/B/floor/calibrat/sweep on a model => inference); (ii) authorization classes — pending-choice vs historical-ruling
vs standing-constraint vs issued-authorization; only pending-choice is NEEDS-OPERATOR; (iii) estimate rule — a first
experiment passes with `est: provisional` + `pilot:` clause; (iv) field d reports the NAMED prerequisite text, never a
program gate; (v) numeric children are refused: a roll-up must be tagged `[roll-up]` and is non-dispatchable."""
import re, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import task_lint_core as L1   # v1 regexes, path checks and block parser

TAGS = re.compile(r'NEEDS-(OWNER|OPERATOR|DECOMPOSITION)')
ROLLUP = re.compile(r'\[roll-up\]|\(roll-up', re.I)
NONINF_DELIV = re.compile(r'\b(scorer|grader|parser|adapter|writer|reader|hook|schema|fixture|unit test|test(?:s)? pass|wire|implement|refactor|'
                          r'port(?:ing)?\b(?!.{0,20}\b(?:bench|measure))|land|merge|commit|rename|delete|document|write-?up|read-?only|zero[- ]inference|'
                          r'no inference|offline|replay (?:of|over) (?:retained|banked|stored|saved)|re-?segment|re-?score|re-?judge|'
                          r'disagreement analysis|reconcil|audit\b|census|lint|register|ingest|emit .{0,30}rows)\b', re.I)
INF_DELIV = re.compile(r'\b(measure|re-?measure|calibrat|floor|sweep|A/B|A/A|ABA|bake-?off|compare .{0,40}\b(?:model|quant|arm|backend)|'
                       r'run (?:the |a |an )?(?:\w+ )?(?:suite|bench|eval|campaign|arm|cohort|screen|smoke|pilot|window|row)|'
                       r'llama-bench|decode .{0,20}t/s|tg128|pp512|generation comparison|recording run|collect .{0,30}(?:responses|transcripts|completions)|'
                       r'run \w[\w-]* against (?:our|the) (?:local )?(?:endpoint|server|model)|benchmark .{0,30}(?:endpoint|model))\b', re.I)
AUTH_ISSUED = re.compile(r'operator decision \d{4}-\d{2}-\d{2}|(operator|coordinator)[^.\n]{0,60}(authori[sz]ed|approved|ruled|ruling|decided|ratified|directive|go-ahead|granted)|'
                         r'(authori[sz]ed|approved|ratified|decided) (?:by the )?(operator|coordinator)|operator \d{4}-\d{2}-\d{2}:|\bruling Q\d\b|OP-[A-Z0-9-]+ (?:DECIDED|APPLIED)|RULING-\d{8}-\d{3}', re.I)
STANDING = re.compile(r'STANDING CONSTRAINT|standing (?:rule|constraint|hold)|DO NOT LAUNCH|hold \(operator|operator hold|human-amendment-only', re.I)
PENDING = re.compile(r'(operator|owner)[^.\n]{0,40}\b(to decide|must decide|decides?|decision (?:owed|pending|package)|choose|pick|select|sign(?:s|-off)?|ratif(?:y|ies))\b|'
                     r'awaiting operator|pending operator|needs operator|OPERATOR DECISION|decide whether|choose between|implement or procure', re.I)
EST = re.compile(r'\best(?:imate)?[:\s]\s*(provisional|~?\d+)', re.I)
SUFF = re.compile(r'\bstop(?:[- ]rule|[- ]on[- ]answer|[- ]on[- ]futility|/continue)\b|\bsufficiency\b|\bfutility\b|\bstop contract\b', re.I)
PILOT = re.compile(r'\bpilot\b.{0,80}\b(bounded|n\s?=\s?\d+|\d+\s?(?:items|rows|prompts|min|h)\b)', re.I)
# An href is an address, not prose: `[text](benchmark-suites.md)` must not make a box "inference" because the
# URL says "bench" (BRF-T1-1 fold 7, ws58 2026-11-02). Classification reads the link TEXT only; the dangling-path
# check (field f) still reads the full text, hrefs included.
HREF = re.compile(r'\]\((?:[^()\s]|\([^()\s]*\))*\)')
AUTOLINK = re.compile(r'<(?:https?|file)://[^>\s]+>|\bhttps?://[^\s)>\]]+')

def prose(text):
    """Box text with markdown link targets and bare URLs removed (link text kept)."""
    return AUTOLINK.sub('', HREF.sub(']', text))

def own_block(text):
    """The box's OWN text: its first line plus continuation lines, EXCLUDING nested checkbox descendants and their
    continuations (a child's requirements or authorizations must not classify the parent)."""
    out, skip_indent = [], None
    for i, l in enumerate(text.split('\n')):
        if i == 0: out.append(l); continue
        m = L1.CHECKBOX.match(l)
        if m: skip_indent = len(m.group(1)); continue
        if skip_indent is not None and (len(l) - len(l.lstrip()) > skip_indent or not l.strip()): continue
        skip_indent = None; out.append(l)
    return '\n'.join(out)

def exec_type(text):
    """(class, basis). Explicit tag > deliverable validation > v1 regex (advisory)."""
    m = re.search(r'\[(non-inference|inference|operator-decision|blocked-external)\]', text)
    if m: return m.group(1), 'explicit'
    head = text.split('\n')[0]
    ni, inf = bool(NONINF_DELIV.search(head)), bool(INF_DELIV.search(head))
    if ni and not inf: return 'non-inference', 'deliverable'
    if inf and not ni: return 'inference', 'deliverable'
    cls, *_ = L1.score(text)
    return cls, 'advisory-regex' + ('-conflict' if ni and inf else '')

UNRESOLVED = re.compile(r'(operator|owner)[^.\n]{0,40}\b(to decide|must decide|must choose|to choose|should choose|choose between|decides? whether|picks?|selects?)\b|'
                        r'awaiting operator|pending operator|needs operator|NEEDS-OPERATOR|decision (?:owed|pending|package)|OPERATOR DECISION(?!\s+\d{4}-\d{2}-\d{2})|implement or procure|'
                        r'\bor\b .{0,40}\bwhichever the operator', re.I)

def decision_kind(text):
    # An UNRESOLVED choice is detected independently of any approval: an earlier authorization never suppresses it.
    if UNRESOLVED.search(text): return 'pending-choice'
    if STANDING.search(text): return 'standing-constraint'
    if AUTH_ISSUED.search(text): return 'issued-authorization'
    if PENDING.search(text): return 'pending-choice'
    if L1.OPER.search(text): return 'historical-ruling' if re.search(r'\d{4}-\d{2}-\d{2}', text) else 'pending-choice'
    return None

def score2(text, children=0):
    full = own_block(text)
    text = prose(full)                      # every classification below reads prose, never an href
    cls, basis = exec_type(text)
    _, f, dang, miss, pre = L1.score(text, children)
    _, f_full, dang, _, _ = L1.score(full, children)   # field f (dangling / retired paths) keeps reading hrefs
    f['e'], f['f'] = f_full['e'], f_full['f']   # size (e) is not classification either: measured on the full block
    dk = decision_kind(text)
    f['h'] = dk == 'pending-choice'
    if cls == 'operator-decision' and dk != 'pending-choice':   # an issued ruling is not a decision box: classify by the work it names
        head = text.split('\n')[0]
        cls, basis = ('inference', 'deliverable-after-authorization') if INF_DELIV.search(head) or L1.INFER.search(text) else ('non-inference', 'deliverable-after-authorization')
    f['c'] = bool(miss) if cls == 'inference' else False
    if cls == 'inference' and 'estimate' in miss:
        e = EST.search(text)
        if e and (e.group(1).isdigit() or (e.group(1).lower() == 'provisional' and PILOT.search(text))): miss = [x for x in miss if x != 'estimate']; f['c'] = bool(miss)
    if cls == 'inference' and re.search(r'\best(?:imate)?[:\s]\s*provisional', text, re.I) and not PILOT.search(text):
        if 'estimate' not in miss: miss = miss + ['estimate']; f['c'] = True
    f['b'] = basis.endswith('conflict')
    f['s'] = cls == 'inference' and not SUFF.search(text)   # sufficiency: an inference task states its stop rule
    tags = sorted(set(TAGS.findall(text)))
    roll = bool(ROLLUP.search(text))
    numeric_child = bool(re.match(r'^\s*[-*] \[ \]\s*\*\*[A-Z][A-Z0-9-]*-[A-Z0-9.]*\d\.\d+\*\*', text.split('\n')[0]))
    return {'class': cls, 'class_basis': basis, 'fails': [k for k, v in f.items() if v], 'missing_c': miss, 'dangling': dang,
            'named_prereq': pre, 'decision_kind': dk, 'tags': tags, 'rollup': roll, 'numeric_child': numeric_child}

def boxes(path):
    lines = open(path, encoding='utf-8', errors='replace').read().split('\n')
    fenced = L1.fenced_lines(lines)          # a box quoted inside a code fence is an example, never a task
    for i, l in enumerate(lines):
        if i in fenced: continue
        m = L1.CHECKBOX.match(l)
        if m and m.group(2) == ' ':
            txt, ch = L1.block(lines, i); yield i + 1, txt, ch

def run_report(paths):
    for p in paths:
        for ln, txt, ch in boxes(p):
            r = score2(txt, ch); print(f"{p}:{ln}: {'OK' if not r['fails'] else 'FAIL ' + ','.join(r['fails'])} [{r['class']}/{r['class_basis']}]"
                                       + (f" decision={r['decision_kind']}" if r['decision_kind'] else '') + (f" tags={r['tags']}" if r['tags'] else ''))
    return 0

def run_migrate(paths):
    bad = 0
    for p in paths:
        for ln, txt, ch in boxes(p):
            r = score2(txt, ch)
            hard = [k for k in r['fails'] if k in ('a', 'd', 'f', 'h', 's')]
            if r['numeric_child']: print(f"{p}:{ln}: REFUSE numeric child id (split must name a disjoint deliverable)"); bad += 1; continue
            if r['rollup'] and not re.search(r'non-dispatchable|do not dispatch', txt, re.I): print(f"{p}:{ln}: REFUSE roll-up without non-dispatchable marker"); bad += 1; continue
            if hard and not r['tags']: print(f"{p}:{ln}: UNTAGGED FAIL {','.join(hard)} [{r['class']}]"); bad += 1
            elif hard: print(f"{p}:{ln}: tagged {r['tags']} fails={hard} (allowed)")
    return 1 if bad else 0

# What each identity field needs, so a refusal names the exact edit (ws58 2026-11-02).
FIELD_HINT = {
    'model': 'model: name it (e.g. Qwen3.8-27B, Q38FN, DS41, gemma)',
    'quant_build': 'quant_build: the quant or build (e.g. Q8_0, IQ4_XS, v10 production, champion, experimental build)',
    'metric': 'metric: what is measured, with direction (e.g. decode t/s, higher is better)',
    'rule': 'rule: the decision rule (keep if / threshold / floor / descriptive, no verdict)',
    'region': 'region: where it runs (CPU quarter Q0-Q3, whole-host, GPU/MI210)',
    'estimate': 'estimate: `est <N> s`, or `est: provisional` plus a bounded `pilot:` (n=<k>, <k> prompts, <k> min)',
}


def missing_fields_text(miss):
    return '; '.join(FIELD_HINT.get(m, m) for m in miss)


# T6-1 relaxed (operator 2026-11-03, decision tool, relax LOOP-50 / T6-1): publish REFUSES only for a box that does not say
# WHAT it measures (model / build identity, check (c)) or that states no STOP RULE (check (s)). A box that does not
# resolve to a real open task is refused by publish_row.task_box. Everything else is a WARNING, printed and recorded in
# the row's publish record (`publish_warnings`); the smoke test still gates every row.
IDENTITY_FIELDS = ('model', 'quant_build')


def publish_findings(txt, ch=0):
    """(refuse, warn): two lists of one-line reasons. refuse = missing model/build identity or missing stop rule."""
    r = score2(txt, ch); refuse, warn = [], []
    if r['tags']: warn.append(f"NEEDS tags present {r['tags']}")
    if r['class'] != 'inference': warn.append(f"class {r['class']} ({r['class_basis']}) — non-inference payload "
                                              "(state the run/measurement the row performs, or tag the box [inference])")
    ident = [m for m in r['missing_c'] if m in IDENTITY_FIELDS]
    other = [m for m in r['missing_c'] if m not in IDENTITY_FIELDS]
    if ident: refuse.append(f"identity incomplete (what it measures): {ident} — add {missing_fields_text(ident)}")
    if other: warn.append(f"identity fields incomplete: {other} — add {missing_fields_text(other)}")
    if 's' in r['fails']: refuse.append('no sufficiency/stop rule stated — add `stop-on-answer when <condition>; stop-on-futility on <condition>; '
                                        'gate-class = futility-only` (inference task must say stop-on-answer / stop-on-futility)')
    if r['rollup']: warn.append('roll-up is non-dispatchable')
    if 'h' in r['fails'] or r['decision_kind'] == 'pending-choice': warn.append('pending operator choice (field h) — route to the operator queue first')
    if 'd' in r['fails']: warn.append(f"untestable prose prerequisite: {r['named_prereq']!r} - name the prerequisite box on a continuation line (`· gate: BOX-ID[, BOX-ID]`) or cite its ID within 160 chars; do not reword the identity line")
    if r['decision_kind'] == 'standing-constraint': warn.append('standing constraint / operator hold named in the box')
    return refuse, warn


# Quiet-host claims (operator co-residency policy 2026-10-22, ws58 2026-11-03): strict GPU-quiet / whole-host is EARNED only
# by a decision-grade champion/candidate baseline or an AutoKernel keep window. A box earns it by an explicit TAG,
# `[decision-grade]` or `[ak-keep]`; prose never does (the policy sentence itself names "decision-grade" and "AK keep"
# and is quoted in boxes that share the host). Advisory: publish_row turns a quiet/whole-host claim on an untagged box
# into a WARNING, never a refusal.
QUIET_EARNED = re.compile(r'\[(?:decision-grade|ak-keep)\]', re.I)
WHOLE_HOST_THREADS = re.compile(r'(?:-t|--threads|threads?\s*[:=]?)\s*96\b|\b96[- ]threads?\b|\bt96\b', re.I)


def quiet_earned(txt):
    """True when the box marks its measurement decision-grade or an AK keep window (the only rows that earn gpu-quiet)."""
    return bool(QUIET_EARNED.search(prose(own_block(txt))))


def whole_host_declared(txt):
    """True when the box declares a 96-thread (whole-host) job, so a 0-95 claim is the row's own thread count."""
    return bool(WHOLE_HOST_THREADS.search(prose(own_block(txt))))


def publish_text(txt, ch=0):
    """The REFUSAL reasons only (empty = publishable); warnings come from publish_findings."""
    return publish_findings(txt, ch)[0]

def run_publish(spec):
    p, ln = spec.rsplit(':', 1); ln = int(ln)
    lines = open(p, encoding='utf-8', errors='replace').read().split('\n'); txt, ch = L1.block(lines, ln - 1)
    why, warn = publish_findings(txt, ch)
    print(f"{spec}: {'PUBLISHABLE' if not why else 'REFUSE — ' + '; '.join(why)}")
    for w in warn: print(f"{spec}: WARN — {w}")
    return 1 if why else 0

# ---------------------------------------------------------------------------------------------------------------------
# DISPATCH mode (handoff standard Rev 1 §2.2, Stage A, 2026-11-19).
#
#   - [ ] **<ID>** [<class>] <imperative task text, one sentence>
#         · done when: <...>
#         · gate: <ID, ID | none>        · inputs: `<path>` `<path>`
#         · tier: <tier> (optional)      · owner: <track|session> (optional)
#
# Verdict = the REPORT rubric (score2) plus grammar checks that apply ONLY to a box that opts into the grammar (carries
# at least one `· <field>:`). A legacy box is judged exactly as `report` judges it, so the grammar never makes an
# untouched legacy box fail. States: open, frozen (`❄ frozen until:` field, or the legacy `❄ FROZEN` prefix), rollup,
# needs-owner. `[~] [>] [!]` stay accepted (retiring them is open operator question §7 Q1).
# ---------------------------------------------------------------------------------------------------------------------
# Size limits (operator decision 4, 2026-11-19). Reported as warnings by box_index / dispatch; never a verdict input.
MAX_OPEN_PER_TRACK = 60
MAX_CONTINUATION_LINES = 24
MAX_HANDOFF_LINES = 4000
SPLIT_HANDOFF_LINES = 6000
CLASSES = ('non-inference', 'inference', 'operator-decision', 'roll-up', 'blocked-external')
TIERS = ('luna', 'terra', 'sol', 'haiku', 'sonnet', 'opus')
DONE_WHEN_REQUIRED = ('non-inference', 'inference')     # classes whose standard-grammar box must state `done when`
FIELD_KEYS = ('done when', 'gate', 'inputs', 'inputs-missing', 'tier', 'owner', 'stop rule', 'model', 'build', 'harness',
              'metric', 'rule', 'region', 'est', 'frozen until', 'previous_task_text', 'supersedes', 'superseded by',
              'roll-up', 'class', 'proposed-by', 'parent', 'brief')
FIELD_RE = re.compile(r'·\s*(?:❄\s*)?(' + '|'.join(re.escape(k) for k in sorted(FIELD_KEYS, key=len, reverse=True))
                      + r')\s*:\s*', re.I)
BOX_ID = re.compile(r'^\s*[-*] \[[ xX~>!]\]\s*\*\*([A-Za-z0-9][A-Za-z0-9._-]*)\*\*')
# Fields a mechanical migration adds as ANNOTATIONS; they never opt a legacy box into the g-* grammar checks
# (spec §6 step 2: class / roll-up / frozen / gate-from-BLOCKED / inputs-missing marks must not change a verdict).
MIGRATION_FIELDS = ('class', 'roll-up', 'frozen until', 'inputs-missing', 'gate', 'supersedes', 'superseded by',
                    'brief')   # `· brief: <ID>` points at a sidecar; it never opts a legacy box into the grammar
# A roll-up carries no work of its own (its children do): rubric a/b/c/e/s do not apply to it (spec §2.2/§2.3).
ROLLUP_WAIVED = ('a', 'b', 'c', 'e', 's')


def box_id(head):
    """The shared id rule (task_lint_core.head_id): first token inside the leading bold span."""
    return L1.head_id(head)
CLASS_TAG = re.compile(r'\[(' + '|'.join(CLASSES) + r')\]')
GATE_REF = re.compile(r'^[A-Za-z][A-Za-z0-9._#-]*$')
LEGACY_FROZEN = re.compile(r'❄\s*FROZEN', re.I)
INPUT_PATH = re.compile(r'`([^`\s]+)`')


def parse_fields(txt):
    """{field: value} from the box's OWN block (first line included). Only known keys after a `·` count."""
    own = own_block(txt)
    out, ms = {}, list(FIELD_RE.finditer(own))
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(own)
        out.setdefault(m.group(1).lower(), ' '.join(own[m.end():end].split()).strip())
    return out


def split_refs(v):
    return [] if not v or v.strip().lower() == 'none' else [r.strip() for r in v.split(',') if r.strip()]


def box_state(txt, fields=None):
    fields = parse_fields(txt) if fields is None else fields
    head = txt.split('\n')[0]
    m = L1.CHECKBOX.match(head)
    if m and m.group(2) in 'xX': return 'done'
    if 'frozen until' in fields or LEGACY_FROZEN.search(head): return 'frozen'
    if ROLLUP.search(head) or 'roll-up' in fields or fields.get('class') == 'roll-up': return 'rollup'
    if 'NEEDS-OWNER' in own_block(txt): return 'needs-owner'
    return 'open'


ANNOTATION_LINE = re.compile(r'^\s*·\s*(?:❄\s*)?(?:section|class|roll-up|inputs-missing|frozen until)\s*:', re.I)


def strip_annotations(txt):
    """The box text minus mechanical-migration annotation lines (`· section:`, `· class:`, `· roll-up:`,
    `· inputs-missing:`, `· frozen until:`), so adding them never changes the rubric verdict (size e, prose d)."""
    return '\n'.join(l for i, l in enumerate(txt.split('\n')) if i == 0 or not ANNOTATION_LINE.match(l))


def dispatch_result(txt, ch=0):
    """Report rubric + parsed §2.2 fields + grammar fails (g-*) for opted-in boxes."""
    r = score2(strip_annotations(txt), ch)
    f = parse_fields(txt)
    head = txt.split('\n')[0]
    bid, tag = box_id(head), CLASS_TAG.search(head)
    fcls = (f.get('class') or '').strip('[] ').split(' ')[0]
    fcls = fcls if fcls in CLASSES else None
    standard, gram = bool(tag) or any(k not in MIGRATION_FIELDS for k in f), []
    cls = tag.group(1) if tag else (fcls or r['class'])
    explicit = bool(tag or fcls)
    if standard:
        if not bid: gram.append('g-id')
        if not explicit: gram.append('g-class')
        if cls in DONE_WHEN_REQUIRED and not f.get('done when') and 'NEEDS-OWNER' not in txt: gram.append('g-done-when')
        if f.get('gate') and not all(GATE_REF.match(x) for x in split_refs(f['gate'])): gram.append('g-gate-prose')
        if f.get('tier') and f['tier'].split()[0].lower() not in TIERS: gram.append('g-tier')
    inputs = INPUT_PATH.findall(f.get('inputs', ''))
    missing = [p for p in inputs if L1.path_exists(p) is False]
    if missing and 'f' not in r['fails']: gram.append('g-inputs')
    state = box_state(txt, f)
    rfails = [k for k in r['fails'] if not (state == 'rollup' and k in ROLLUP_WAIVED)]
    if explicit and cls != 'inference': rfails = [k for k in rfails if k not in ('b', 'c', 's')]
    elif explicit: rfails = [k for k in rfails if k != 'b']
    fails = rfails + gram
    return {'id': bid, 'class': cls, 'class_basis': 'explicit' if explicit else r['class_basis'],
            'standard': standard, 'fields': f, 'done_when': f.get('done when'), 'gate': split_refs(f.get('gate', '')),
            'inputs': inputs, 'inputs_missing': missing, 'tier': f['tier'].split()[0] if f.get('tier') else None,
            'owner': f.get('owner'), 'frozen_until': f.get('frozen until'), 'state': state,
            'ok': not fails, 'fails': fails, 'report_fails': r['fails'], 'tags': r['tags']}


def run_dispatch(paths, as_json=False):
    """Advisory like report: exit 0 always. One line per open box (JSONL with --json)."""
    for p in paths:
        for ln, txt, ch in boxes(p):
            r = dispatch_result(txt, ch)
            if as_json: print(json.dumps({'file': p, 'line': ln, **r}, sort_keys=True)); continue
            print(f"{p}:{ln}: {'OK' if r['ok'] else 'FAIL ' + ','.join(r['fails'])} [{r['class']}/{r['state']}/"
                  f"{'standard' if r['standard'] else 'legacy'}]" + (f" gate={r['gate']}" if r['gate'] else '')
                  + (f" inputs_missing={r['inputs_missing']}" if r['inputs_missing'] else ''))
    return 0


# ---------------------------------------------------------------------------------------------------------------------
# DIFF-SCOPED GATE (spec §5/§6 step 1; operator decision 5, 2026-11-19). Judges ONLY open boxes the diff touches.
#   rule a (no done-condition; includes g-done-when): FAILS by default — `done when` is required on new/touched boxes.
#   rule f (dangling inputs; includes g-inputs):      WARN only.
# Untouched legacy boxes are never judged here (they surface only in the warn-only TASK-LINT column).
# HANDOFF_BOX_GATE overrides: default (per-rule table below) | warn (everything warns) | off | enforce (a and f fail).
# ---------------------------------------------------------------------------------------------------------------------
DIFF_GATE_ENV = 'HANDOFF_BOX_GATE'
DIFF_GATE_DEFAULT = 'warn'  # operator 2026-12-04: advisory by default; HANDOFF_BOX_GATE=default|enforce restores blocking
# Rule k (task-brief layer P2, operator amendment 2026-11-20: EVERY box must have a brief). Rolled out like rule a:
#   k          touched open box has no brief sidecar (handoffs/active/briefs/<ID>.md) or no ID to key one: WARN first
#   k-mismatch the brief's box_text_sha != the box's text_sha (box text changed / brief for another box):  FAILS
#   k-stale    a touched brief does not compile (path/symbol/acceptance dry check):                         WARN
# Promote `k` to enforce here once the backfill job has covered the legacy boxes.
DIFF_GATE_RULE_MODES = {'a': 'enforce', 'f': 'warn', 'k': 'warn', 'k-mismatch': 'enforce', 'k-stale': 'warn',
                        'k-accept-auto': 'enforce', 'k-acceptance': 'warn'}
DIFF_GATE_EXEMPT_K = ('rollup', 'frozen')                  # no work of their own to brief
DIFF_GATE_RULES = {'a': 'a', 'g-done-when': 'a', 'f': 'f', 'g-inputs': 'f'}
DIFF_GATE_PATHS = ('handoffs/active/', 'handoffs/blocked/')
DONE_WHEN_TEXT = re.compile(r'done[- ]when', re.I)
DIFF_GATE_EXEMPT_A = ('rollup', 'frozen', 'needs-owner')   # states that legitimately carry no done-condition
DIFF_GATE_HINT = {
    'a': ("add a done-condition as a continuation line directly under the box, indented deeper than the `- [ ]`:\n"
          "        · done when: <test command | file+field | tick verdict text | row PASS>\n"
          "      or run `python3 scripts/handoffs/handoff_box.py add --file F --track T --id ID --class C --text ... "
          "--done-when ...`; a draft without one may carry `NEEDS-OWNER` instead"),
    'f': "fix or remove the backticked path(s) that do not exist: {missing}",
    'k': ("every box needs a brief: `python3 scripts/coordination/taskflow/brief.py write <ID> --where repo:path[::sym] "
          "--approach ... --acceptance '<done-when command>' [--non-goal ...]` (or `handoff_box.py add ... --brief-*`)"),
    'k-mismatch': ("the brief was written for different box text (box_text_sha mismatch) — re-brief with "
                   "`brief.py write <ID> ...`; the box first line is identity and never changes to fit a brief"),
    'k-stale': "the brief does not compile: {missing} — fix it, then `brief.py compile <ID>`",
    'k-accept-auto': ("the brief says `accepted: auto` but its acceptance is not the box's literal done-when (D3) — "
                      "make acceptance the done-when command, or set `accepted: pending|owner`"),
    'k-acceptance': ("the brief's acceptance differs from the box's done-when — acceptance is the RUNNABLE form of the "
                     "done-when, never a second target; the owner must accept it (`handoff_box.py brief accept <ID>`)"),
}
BRIEF_DIR = 'handoffs/active/briefs/'


def _brief_mod():
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'coordination')
    if p not in sys.path: sys.path.insert(0, p)
    from taskflow import brief  # noqa: PLC0415 — lazy (brief imports this module)
    return brief


def brief_rule(repo, r, head_sha):
    """Rule k for one touched box: [] | ['k'] | ['k-mismatch'] (cheap: identity only, no compile)."""
    if r['state'] in DIFF_GATE_EXEMPT_K: return []
    if not r['id']: return ['k']
    st = _brief_mod().cached_state(repo, r['id'], head_sha, (r.get('fields') or {}).get('brief'))['brief']
    return ['k'] if st == 'none' else ['k-mismatch'] if st == 'orphaned' else []


def acceptance_rule(res):
    """Acceptance-vs-done-when lint (P4, §1.5/D3) on one compile result: None | 'k-accept-auto' | 'k-acceptance'.
    auto-accepted but not the literal done-when FAILS; any other mismatch warns until an owner has accepted it."""
    if res.get('acceptance_matches_done_when'): return None
    if res.get('accepted') == 'auto': return 'k-accept-auto'
    return None if res.get('accepted') in ('owner', 'rejected') else 'k-acceptance'


def touched_brief_findings(repo, added):
    """[(relpath, 1, [rule], info)] for every brief sidecar the diff adds/changes: a full (cached) compile."""
    out = []
    for rel in sorted(added):
        if not rel.startswith(BRIEF_DIR) or not os.path.exists(os.path.join(str(repo), rel)): continue
        res = _brief_mod().compile_brief(os.path.basename(rel)[:-3], repo)
        # Compilation is intentionally open-only. A completed box still owns its
        # historical sidecar; require a unique matching identity before exempting it.
        if res['state'] == 'orphaned' and res.get('box') is None:
            BM = _brief_mod()
            BI, _, lint = BM._handoff_libs()
            doc = BM.parse_text(open(os.path.join(str(repo), rel), encoding='utf-8').read())
            hits = []
            for directory in BM.BOX_DIRS:
                for path in (BM.Path(repo) / directory).glob('*.md'):
                    contents = path.read_text(encoding='utf-8').splitlines()
                    fenced = lint.fenced_lines(contents)
                    for i, line in enumerate(contents):
                        if i in fenced or lint.head_id(line) != doc['id']:
                            continue
                        match = lint.CHECKBOX.match(line)
                        hits.append((bool(match and match.group(2) in 'xX'), BI.text_sha(line)))
            if (doc.get('id') == os.path.basename(rel)[:-3]
                    and hits == [(True, BM.sha_norm(doc.get('box_text_sha')))]):
                continue
        rule = {'orphaned': 'k-mismatch', 'stale': 'k-stale'}.get(res['state'])
        if rule: out.append((rel, 1, [rule], {'inputs_missing': res['stale_list'], 'fails': res['stale_list']}))
        elif res['state'] != 'none':
            acc = acceptance_rule(res)
            if acc: out.append((rel, 1, [acc], {'inputs_missing': [], 'fails': []}))
    return out


OPERATOR_DECISION_TAG = re.compile(r'\[operator-decision\]', re.IGNORECASE)
DATED_RULING_RECORD = re.compile(r'operator decision \d{4}-\d{2}-\d{2}|operator \d{4}-\d{2}-\d{2}:')


def check_ruling_citations(text, rulings_dir=None, resolved=False):
    """Non-retroactive, diff-scoped helper (call it only on boxes a diff touches/resolves; never on history).
    Returns finding strings: every cited RULING-YYYYMMDD-NNN must exist in the ledger; a RESOLVED `[operator-decision]`
    box must cite a valid RULING id or carry an explicit dated ruling record."""
    if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import rulings_ledger as RL
    ledger = RL.load_ledger(rulings_dir or RL.DEFAULT_DIR)
    ok, unresolved = RL.resolve_citations(text, ledger)
    out = [f'cites unknown ruling {u}' for u in unresolved]
    if resolved and OPERATOR_DECISION_TAG.search(text) and not ok and not DATED_RULING_RECORD.search(text):
        out.append('resolved [operator-decision] box cites no valid RULING-YYYYMMDD-NNN or dated ruling record')
    return out


def diff_gate_mode(explicit=None):
    m = (explicit or os.environ.get(DIFF_GATE_ENV) or DIFF_GATE_DEFAULT).strip().lower()
    return m if m in ('off', 'warn', 'enforce', 'default') else DIFF_GATE_DEFAULT


def _rule_severity(mode, rule):
    if mode == 'enforce' and rule.startswith('k'):   # `enforce` is the a/f switch; rule k follows its own table
        return DIFF_GATE_RULE_MODES[rule]
    return {'off': 'off', 'warn': 'warn', 'enforce': 'enforce'}.get(mode) or DIFF_GATE_RULE_MODES.get(rule, 'warn')


def added_lines(repo, base=None, removed=None):
    """{relpath: {new-file line numbers added/changed}} for handoff .md files. base=None -> staged diff.
    If `removed` is a dict it is filled with {relpath: set of stripped removed line texts} (move detection)."""
    import subprocess
    cmd = ['git', '-C', str(repo), 'diff', '-U0', '--no-color', '--no-ext-diff', base or '--cached', '--', *DIFF_GATE_PATHS]
    # Keep GIT_INDEX_FILE: a pathspec commit / hook runs against a temporary index and the gate must judge THAT
    # (Fable review S3). Only GIT_DIR / GIT_WORK_TREE are dropped, because `-C repo` names the tree.
    env = {k: v for k, v in os.environ.items() if k not in ('GIT_DIR', 'GIT_WORK_TREE')}
    out = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=120).stdout
    res, cur = {}, None
    for l in out.split('\n'):
        if l.startswith('+++ '):
            cur = l[6:] if l.startswith('+++ b/') and l.endswith('.md') else None
            if cur: res.setdefault(cur, set())
        elif l.startswith('--- '):
            cur = None
        elif l.startswith('@@') and cur:
            m = re.search(r'\+(\d+)(?:,(\d+))?', l)
            st, n = int(m.group(1)), int(m.group(2) if m.group(2) is not None else 1)
            res[cur].update(range(st, st + n))
        elif l.startswith('-') and cur and removed is not None:
            removed.setdefault(cur, set()).add(l[1:].strip())
    return res


def touched_box_findings(repo, base=None):
    """[(relpath, line, [rule, ...], dispatch_result)] for every OPEN box the diff TOUCHES (Fable review S1/S1b):
    touched = its FIRST line is in the added set, or it carries `· field:` lines and one of THOSE changed. Ticking or
    adding a nested child, or appending a plain evidence line under a box, does not touch the parent. The literal
    `done when` is demanded only of a box whose first line is NEW in the diff; an edited legacy box is judged by
    rubric field a (the hint is still printed)."""
    out, removed = [], {}
    touched = added_lines(repo, base, removed)
    for rel, added in sorted(touched.items()):
        p = os.path.join(str(repo), rel)
        if not added or not os.path.exists(p): continue
        lines = open(p, encoding='utf-8', errors='replace').read().split('\n')
        for ln, txt, ch in boxes(p):
            _, own_nums = L1.own_block(lines, ln - 1)
            # migration annotations (class / roll-up / frozen / inputs-missing / section) never touch a box
            field_nums = {n + 1 for n in own_nums[1:] if FIELD_RE.search(lines[n]) and not ANNOTATION_LINE.match(lines[n])}
            # a first line that the same diff REMOVED elsewhere in the file is a MOVE (Backlog placement), not new
            head_new = ln in added and lines[ln - 1].strip() not in removed.get(rel, set())
            if not head_new and not (field_nums & added): continue
            r = dispatch_result(txt, ch)
            bad = {DIFF_GATE_RULES[k] for k in r['fails'] if k in DIFF_GATE_RULES}
            if head_new and not DONE_WHEN_TEXT.search(own_block(txt)): bad.add('a')   # decision 5, new boxes only
            bad = sorted(bad)
            if r['state'] in DIFF_GATE_EXEMPT_A or 'OWNER' in r['tags']: bad = [k for k in bad if k != 'a']
            try:
                if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
                    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
                import box_index as _BI  # noqa: PLC0415
                bad += brief_rule(repo, r, _BI.text_sha(lines[ln - 1]))
            except Exception as exc:  # noqa: BLE001 — rule k must never break the a/f gate
                print(f"DIFF-GATE: rule k unavailable ({type(exc).__name__}: {exc})", file=sys.stderr)
            out.append((rel, ln, bad, r))
    try:
        out += touched_brief_findings(repo, [k for k, v in touched.items() if v])
    except Exception as exc:  # noqa: BLE001
        print(f"DIFF-GATE: brief compile unavailable ({type(exc).__name__}: {exc})", file=sys.stderr)
    return out


def touched_ruling_findings(repo, base=None):
    """Non-retroactive diff-scoped ruling-citation checks on added/closed boxes in handoffs/active/*.md."""
    out, removed = [], {}
    touched = added_lines(repo, base, removed)
    rulings_dir = os.path.join(str(repo), 'docs', 'governance', 'rulings')
    for rel, added in sorted(touched.items()):
        p = os.path.join(str(repo), rel)
        if not added or not os.path.exists(p): continue
        lines = open(p, encoding='utf-8', errors='replace').read().split('\n')
        for ln in sorted(added):
            if ln < 1 or ln > len(lines): continue
            raw = lines[ln - 1]
            m = re.match(r'^(\s*)-\s+\[([ xX])\]\s+', raw)
            if not m: continue
            resolved = m.group(2).lower() == 'x'
            # Gather immediate indented continuation lines for this box
            indent = len(m.group(1))
            block = [raw]
            j = ln
            while j < len(lines) and (not lines[j].strip() or len(lines[j]) - len(lines[j].lstrip(' ')) > indent):
                block.append(lines[j])
                j += 1
            for msg in check_ruling_citations('\n'.join(block), rulings_dir=rulings_dir, resolved=resolved):
                out.append((rel, ln, msg))
    return out


def diff_gate(repo, base=None, mode=None):
    """(lines, n_errors). n_errors counts touched-box rule failures whose severity is `enforce`."""
    mode = diff_gate_mode(mode)
    if mode == 'off': return ['DIFF-GATE: off'], 0
    finds = touched_box_findings(repo, base)
    lines, nerr = [], 0
    for rel, ln, bad, r in finds:
        for rule in bad:
            sev = _rule_severity(mode, rule)
            if sev == 'off': continue
            nerr += sev == 'enforce'
            hint = DIFF_GATE_HINT[rule].format(missing=' '.join(r['inputs_missing'] or r.get('fails', [])))
            lines.append(f"{'ERROR' if sev == 'enforce' else 'WARN'} DIFF-GATE {rel}:{ln}: touched open box fails rule {rule} — {hint}")
    for rel, ln, msg in touched_ruling_findings(repo, base):
        sev = 'enforce' if mode == 'enforce' else 'warn'
        nerr += sev == 'enforce'
        lines.append(f"{'ERROR' if sev == 'enforce' else 'WARN'} DIFF-GATE {rel}:{ln}: ruling check — {msg}")
    nbad = sum(1 for f in finds if f[2])
    lines.append(f"DIFF-GATE ({mode}; {DIFF_GATE_ENV}=off|warn|enforce|default): {len(finds)} touched open box(es), "
                 f"{nbad} failing a/f/k, {nerr} error(s)")
    return lines, nerr


def run_diff(args):
    base = next((a.split('=', 1)[1] for a in args if a.startswith('--base=')), None)
    mode = next((a.split('=', 1)[1] for a in args if a.startswith('--mode=')), None)
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    lines, n = diff_gate(repo, base, mode)
    print('\n'.join(lines))
    return 1 if n else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] not in ('report', 'migrate', 'publish', 'dispatch', 'diff'): print(__doc__); sys.exit(2)
    sys.exit({'report': lambda: run_report(a[1:]), 'migrate': lambda: run_migrate(a[1:]), 'publish': lambda: run_publish(a[1]),
              'dispatch': lambda: run_dispatch([x for x in a[1:] if x != '--json'], '--json' in a[1:]),
              'diff': lambda: run_diff(a[1:])}[a[0]]())
