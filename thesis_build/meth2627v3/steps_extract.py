"""Capture every step card of the version 3 methodology as data (steps_v3.json) for the steps-only Word file, the Excel tracker and the deck.
Run after the figures exist: python3 steps_extract.py"""
import json, os, re
import c_lib, dsl

REC = []
_orig = c_lib.step


def rec_step(code, title, papers, part='', **kw):
    do = kw.get('do'); st = kw.get('settings'); ck = kw.get('check')
    REC.append(dict(code=code, title=title, part=part,
                    what=kw.get('what', ''), why=kw.get('why', ''), data=kw.get('data', ''),
                    do=list(do) if isinstance(do, (list, tuple)) else ([do] if do else []),
                    settings=list(st) if isinstance(st, (list, tuple)) else ([st] if st else []),
                    check=list(ck) if isinstance(ck, (list, tuple)) else ([ck] if ck else []),
                    out=kw.get('out', ''), alt=kw.get('alt', ''), q=kw.get('q', ''),
                    papers=[dict(ref=p[0], did=p[1], follow=p[2]) for p in papers]))
    return _orig(code, title, papers, part=part, **kw)


c_lib.step = rec_step
import c1_front, c2_field, c3_uav, c4_obj1, c5_obj2, c6_obj3, c6b_staghead, c7_leaf, c7b_link, c7c_pot, c8_end  # noqa: E402
for m in (c1_front, c2_field, c3_uav, c4_obj1, c5_obj2, c6_obj3, c6b_staghead, c7_leaf, c7b_link, c7c_pot, c8_end):
    m.add()

# samples used: default from DATA when not given (same rule as c_lib.step)
for r in REC:
    if not r['data']:
        r['data'] = next((v for k, v in c_lib.DATA.items() if r['part'].startswith(k)), '')
    r['refs'] = []
    for p in r['papers']:
        for x in p['ref'].split(';'):
            x = x.strip()
            if x and x not in r['refs']: r['refs'].append(x)
codes = [r['code'] for r in REC]
for i, r in enumerate(REC):
    r['prev'] = codes[i - 1] if i else ''
    r['next'] = codes[i + 1] if i + 1 < len(codes) else ''

GROUP = [('A Field', 'Part A – Field experiment and data collection', 'field data (canopy and leaf), farmers\' fields, glasshouse summary'),
         ('B UAV', 'Part B – UAV image processing', 'canopy level'), ('C Features', 'Part C – Features of the four cameras', 'canopy level'),
         ('D Split', 'Part D – Split, validation and the single z-score', 'canopy level (rules for every level)'),
         ('Objective 1', 'Objective 1 – Characterisation of white rust', 'canopy level'), ('Objective 2', 'Objective 2 – Detection and severity through data fusion', 'canopy level'),
         ('Objective 3', 'Objective 3 – Pre-symptomatic prediction', 'canopy level'), ('S ', 'Part S – Plot-level staghead severity', 'canopy level (plot)'),
         ('L ', 'Part L – ASD leaf spectra', 'leaf level'), ('K ', 'Part K – Link of leaf and canopy', 'leaf ↔ canopy'), ('N ', 'Part N – Glasshouse pot study', 'plant level')]
for r in REC:
    g = next(((k, n, lv) for k, n, lv in GROUP if r['part'].startswith(k.strip())), None)
    assert g, r['part']
    r['group'], r['level'] = g[1], g[2]
    # objective served by each step (for the tracker)
    c = r['code']
    if r['group'].startswith('Part L') or r['group'].startswith('Part N'):
        obj = {'L5': 'Objective 1', 'L6': 'Objective 2', 'L7': 'Objective 2', 'L8': 'Objective 2', 'L9': 'Objective 3',
               'N13': 'Objective 1', 'N14': 'Objective 2', 'N15': 'Objective 3', 'N16': 'Objective 1'}
        r['objective'] = next((v for k, v in obj.items() if c.startswith(k)), 'Data and preparation (all objectives)')
    elif r['group'].startswith('Objective'):
        r['objective'] = r['group'].split(' –')[0]
    elif r['group'].startswith('Part S'):
        r['objective'] = 'Objectives 1–2 (staghead)'
    elif r['group'].startswith('Part K'):
        r['objective'] = 'Objectives 1–2 (leaf–canopy link)'
    else:
        r['objective'] = 'Data and preparation (all objectives)'

blocks, F, T = dsl.resolve()
TABS = {b['key']: dict(rows=b['rows'], caption=b['caption']) for b in blocks if b['t'] == 'tab' and not str(b['key']).startswith('card_')}
cj = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'content.json')))
bl = cj['blocks']; k = next(i for i, b in enumerate(bl) if b['t'] == 'h1' and b['text'] == 'References')
REFS = [b['text'] for b in bl[k + 1:] if b['t'] == 'p']
json.dump(dict(steps=REC, groups=[dict(key=k, name=n, level=lv) for k, n, lv in GROUP], tables=TABS, refs=REFS),
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'steps_v3.json'), 'w'), ensure_ascii=False, indent=0)
print('steps', len(REC), 'sub-steps', sum(len(r['do']) for r in REC), 'tables', len(TABS), 'refs', len(REFS))
