"""Capture the step cards of the 2025-26 leaf methodology (asd2526meth/b_steps.py) into partL_steps.json, so the analysis files quote the same
concept, justification, papers and actions as the methodology document."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); MD = '/home/user/meta/thesis_build/asd2526meth'; sys.path.insert(0, MD); os.chdir(MD)
import c_lib
CAP = []
def step(code, title, papers, part='', **kw):
    CAP.append(dict(code=code, title=title, papers=[list(p) for p in papers], what=kw.get('what', ''), why=kw.get('why', ''), do=kw.get('do', []), settings=kw.get('settings', ''),
                    check=kw.get('check', []), out=kw.get('out', ''), alt=kw.get('alt', ''), q=kw.get('q', '') or c_lib.QBANK.get(code, '') if hasattr(c_lib, 'QBANK') else kw.get('q', '')))
c_lib.step = step
import b_steps
b_steps.step = step
b_steps.add()
json.dump(CAP, open(os.path.join(HERE, 'partL_steps.json'), 'w'), ensure_ascii=False, indent=1)
print(len(CAP), [s['code'] for s in CAP])
