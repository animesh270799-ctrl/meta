"""Steps-only Word file of the 2026-27 methodology (version 3): objective by objective, every step with its numbered sub-steps,
settings, checks, output and references. Data from ../meth2627v3/steps_v3.json (python3 ../meth2627v3/steps_extract.py first).
Build: python3 build_steps.py && NODE_PATH=/opt/node22/lib/node_modules node chair_build.js && python3 ../satmet/to_pdf.py <docx> <pdf>"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'meth2627v3')
D = json.load(open(os.path.join(SRC, 'steps_v3.json')))
S, TAB, REFS = D['steps'], D['tables'], D['refs']
B = []
def h1(t, newpage=True): B.append(dict(t='h1', text=t, newpage=newpage))
def h2(t): B.append(dict(t='h2', text=t))
def h3(t): B.append(dict(t='h3', text=t))
def p(t): B.append(dict(t='p', text=t))
def nl(*it): B.append(dict(t='nl', items=list(it)))
def tab(key, rows, cap, widths, size=15, boldfirst=False, nokeep=True): B.append(dict(t='tab', key=key, rows=rows, caption=cap, widths=widths, size=size, boldfirst=boldfirst, nokeep=nokeep))
def fig(key, f, cap, width=620): B.append(dict(t='fig', key=key, file=f, caption=cap, width=width))
def T(key, cap=None, widths=None, size=14):
    t = TAB[key]; r = t['rows']; n = len(r[0])
    tab('t_' + key, r, cap or t['caption'], widths or [int(9600 / n)] * n, size=size)

B.append(dict(t='title', title='White rust of Indian mustard, season 2026-27: steps and sub-steps of the analysis (version 3)',
              subtitle='Objective by objective and level by level – canopy (UAV), leaf (ASD) and plant (glasshouse): every step with its numbered sub-steps, settings, checks, output and references. Companion of the full methodology (version 3) and of the Excel tracker.',
              lines=['Animesh Panda · Ph.D. (Agricultural Physics) · ICAR-Indian Agricultural Research Institute, New Delhi',
                     'Follow the steps in order; tick every check before the next step. The concept, justification and the paper-by-paper comparison of every step are in the full methodology document (same step codes).',
                     'Sub-step codes: the step code followed by the number of the sub-step (for example A3-2 = sub-step 2 of Step A3). The same codes are used in the Excel tracker.']))
B.append(dict(t='toc'))
h1('How to use this file')
nl('Work through the chapters in order: Part A (field and data collection) → Part B (UAV processing) → Part C (features) → Part D (split, validation, single z-score) → Objectives 1, 2 and 3 (canopy level) → Part S (stagheads) → Part L (leaf level) → Part K (leaf–canopy link) → Part N (glasshouse, plant level).',
   'Each step has one table: objective and level of analysis; position (previous and next step); purpose; input samples; numbered sub-steps; settings; checks; output → next step; references.',
   'Do the sub-steps in their order and tick every check before moving on; write the date and any change in the Excel tracker (same codes).',
   'The z-score is done once, at the beginning (Step D3; leaves at the end of Step L4; plants in Step N12); no later step scales the data again.',
   'The 15 test plots (test pots, test leaves) are fixed before the first flight and used once, at the end of each objective.')
T('levels', widths=[1400, 2500, 2100, 2000, 1600])
rows = [['Chapter (objective, level)', 'Steps', 'Number of steps', 'Number of sub-steps']]
for g in D['groups']:
    st = [r for r in S if r['group'] == g['name']]
    rows.append(['%s (%s)' % (g['name'], g['level']), '%s … %s' % (st[0]['code'], st[-1]['code']), str(len(st)), str(sum(len(r['do']) for r in st))])
rows.append(['All', '', str(len(S)), str(sum(len(r['do']) for r in S))])
tab('overview', rows, 'Overview of the chapters, steps and sub-steps.', [4600, 1900, 1500, 1600], size=15)
T('objectives', widths=[2300, 2600, 2300, 2400])
h1('Data-collection timelines and designs')
h2('Field (NePPA) – canopy and leaf data')
T('tl_field', widths=[1300, 800, 750, 750, 750, 850, 750, 850, 800, 800, 600, 800], size=12)
T('tl_field_bio', widths=[2400, 1300, 1300, 1700, 1500, 1400])
T('treat', widths=[900, 1600, 2600, 1500, 1500, 1500])
fig('layout', os.path.join(SRC, 'fig', 'g02_layout.png'), 'Field layout 2026-27: healthy block (plots 1–12), 10 m buffer and inoculated block (R3, R2, R1); colours show the fixed 7:3 split (Step D1).')
h2('Glasshouse – plant data')
T('tl_glass', widths=[1500, 1000, 1100, 1100, 900, 1100, 1100, 800, 1000], size=13)
T('tl_glass_bio', widths=[2400, 1300, 1300, 1700, 1500, 1400])
fig('potlayout', os.path.join(SRC, 'fig', 'g19_pot_layout.png'), 'Glasshouse pot layout (user\'s design): healthy pots 1–12 (isolation compartment); inoculated pots 13–24 (R3), 25–36 (R2), 37–48 (R1).')
T('potplan', widths=[900, 1200, 1300, 1600, 1550, 1550, 1500])
h2('Farmers\' fields – independent test')
T('flagcode', widths=[1900, 2100, 2600, 3000])

def card(r):
    rows = [['Step ' + r['code'], r['title']],
            ['Objective · level', '%s · %s' % (r['objective'], r['level'])],
            ['Position', ('after Step %s' % r['prev'] if r['prev'] else 'first step') + ' · ' + ('before Step %s' % r['next'] if r['next'] else 'last step')],
            ['Purpose', r['what']], ['Input (samples used)', r['data']]]
    for i, d in enumerate(r['do']): rows.append(['%s-%d' % (r['code'], i + 1), d])
    if r['settings']: rows.append(['Settings', '; '.join(r['settings'])])
    if r['check']: rows.append(['Check before the next step', '\n'.join('☐ ' + c for c in r['check'])])
    rows.append(['Output → next step', r['out']])
    rows.append(['References', '; '.join(r['refs'])])
    tab('card_' + r['code'].replace('.', '_'), rows, 'Step %s – %s.' % (r['code'], r['title']), [2000, 7600], size=16, boldfirst=True)

for gi, g in enumerate(D['groups']):
    st = [r for r in S if r['group'] == g['name']]
    h1('%d. %s' % (gi + 1, g['name']))
    p('Level of analysis: %s. Steps %s to %s (%d steps, %d sub-steps).' % (g['level'], st[0]['code'], st[-1]['code'], len(st), sum(len(r['do']) for r in st)))
    rows = [['Step', 'Title', 'Objective', 'Sub-steps']] + [[r['code'], r['title'], r['objective'], str(len(r['do']))] for r in st]
    tab('list_%d' % gi, rows, 'Steps of %s.' % g['name'], [900, 5600, 2200, 900], size=14)
    for r in st:
        h3('Step %s – %s' % (r['code'], r['title']))
        card(r)
h1('References')
for ref in REFS: B.append(dict(t='p', text=ref))
# number tables and figures (no {T:} references are used here)
OUT = '/home/user/meta/thesis_build/outputs/White_rust_2026-27_v3_steps_and_substeps.docx'
json.dump(dict(blocks=B, figdir=os.path.join(SRC, 'fig'), out=OUT, author='Animesh Panda', doctitle='White rust 2026-27 – steps and sub-steps (version 3)',
               header='White rust of Indian mustard · 2026-27 · steps and sub-steps (version 3)'), open(os.path.join(HERE, 'content.json'), 'w'), ensure_ascii=False)
print('blocks', len(B), 'step tables', len(S))
