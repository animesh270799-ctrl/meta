"""Helpers: every step = one method card (what, why, how to do it, settings, checks, output, notes, question) + one table of disease papers
(what they did in that step and how my step follows them)."""
from dsl import *

BOX = '☐ '
ROWS = [('what', 'Concept (what)'), ('why', 'Why (justification)'), ('pos', 'Position in the analysis'), ('data', 'Samples used'), ('settings', 'Settings'),
        ('papers', 'What the papers did'), ('match', 'How I follow the papers'), ('mine', 'How to do it with my data'), ('check', 'Check before the next step'),
        ('out', 'Output → next step'), ('alt', 'Notes and alternatives'), ('q', 'Interview question'), ('refs', 'References')]
DATA = {'A': 'All 48 plots (field records of 2026-27).', 'B': 'All 48 plots on every flight date (baseline + 13 dates), every camera.', 'C': 'All 192 subplots on every flight date (baseline + 13 dates), every camera.',
        'D': 'All samples; the split decides which plots train and which test.', 'Objective 2': '33 training plots (1320 subplot-dates per camera) for selection, tuning and fitting; 15 test plots (600) used once.',
        'Objective 3': 'Pre-symptomatic samples: 396 from the training plots, 180 from the test plots.', 'L': 'ASD leaf table (7488 leaves; 5148 training, 2340 test).', 'K': 'Matched leaf–canopy table.', 'S': 'Plot-dates from flowering onward (48 plots; 33 training, 15 test).', 'N': '48 pots (36 inoculated, 12 healthy; one plant each) on 10 dates; 33 training and 15 test pots.'}
from qbank import Q as QBANK
STEPS = []          # (part, code, title) for the master checklist
PAPERS = []         # (code, title, [references]) for the cross-check table


def num(*items):
    return '\n'.join('(%d) %s' % (i + 1, t) for i, t in enumerate(items))


def ticks(*items):
    return '\n'.join(BOX + t for t in items)


def L(*items):
    return '\n'.join('• ' + t for t in items)


def step(code, title, papers, part='', **kw):
    """papers = list of (reference, what they did, how my step follows it); kw: what, why, data, do (list), settings, check (list), out, alt, q."""
    STEPS.append((part, code, title)); PAPERS.append((code, title, [r[0] for r in papers]))
    h3('Step %s – %s' % (code, title))
    kw = dict(kw)
    do = kw.pop('do', None); st = kw.pop('settings', None)
    if do: kw['mine'] = num(*do) if isinstance(do, (list, tuple)) else do
    if st: kw['settings'] = '; '.join(st) if isinstance(st, (list, tuple)) else st
    kw['papers'] = '\n'.join('• %s: %s' % (r[0], r[1]) for r in papers)
    kw['match'] = '\n'.join('• %s: %s' % (r[0], r[2]) for r in papers)
    if isinstance(kw.get('check'), (list, tuple)): kw['check'] = ticks(*kw['check'])
    if not kw.get('data'):
        kw['data'] = next((v for k, v in DATA.items() if part.startswith(k)), '')
    if not kw.get('q') and code in QBANK: kw['q'] = QBANK[code]
    refs = []
    for r in papers:
        for x in r[0].split(';'):
            x = x.strip()
            if x and x not in refs: refs.append(x)
    kw['refs'] = '; '.join(refs)
    kw['pos'] = '{{POS:%s}}' % code
    rows = [['Step %s' % code, title]] + [[lab, kw[k]] for k, lab in ROWS if kw.get(k)]
    key = 'card_' + code.replace('.', '_')
    tab(key, rows=rows, caption='Step %s – %s.' % (code, title), widths=[2100, 7500], size=17, boldfirst=True, nokeep=True)


def demo(key, rows, caption, widths=None, size=16):
    tab(key, rows=rows, caption=caption + ' (demo data)', widths=widths, size=size)
