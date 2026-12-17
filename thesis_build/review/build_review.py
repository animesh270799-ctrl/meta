"""Assemble the review manuscript: content blocks, citation checks, reference list, content.json for chair_build.js."""
import json, os, re, sys, unicodedata
from dsl import B, resolve
import r1_front, r2_scales, r3_models
from refs_corpus import CORPUS
from refs_manual import MANUAL
from refs_web import WEB
from corpus_class import RAW

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'outputs', 'Review_AI_multimodal_sensing_white_rust_mustard.docx')
REFS = {**CORPUS, **MANUAL, **WEB}
assert len(REFS) == len(CORPUS) + len(MANUAL) + len(WEB) == 138, 'duplicate reference keys'
assert set(REFS) == set(RAW), set(REFS) ^ set(RAW)

r1_front.add(); r2_scales.add(); r3_models.add()


def texts(b):
    """All prose of one block."""
    out = []
    for k in ('text', 'caption', 'label', 'title'):
        if isinstance(b.get(k), str): out.append(b[k])
    for k in ('items', 'lines'):
        if isinstance(b.get(k), list): out += [x for x in b[k] if isinstance(x, str)]
    if b['t'] == 'tab': out += [c for row in b['rows'] for c in row]
    return out


ALL = '\n'.join(t for b in B for t in texts(b))
ALL = ALL.replace('**', '').replace('~~', '')

# ---- 1. every reference key is cited, in the right author format
def n_authors(ref):
    head = ref.split(' (')[0]
    if 'et al.' in head or '...' in head: return 3
    if head.startswith('Neetu, Ray'): return 2          # first author has a single name
    return max(1, len(re.findall(r"(?:^|, |& )[A-ZÀ-Ž][\w'’\-À-ž ]*?, (?:[A-Z][a-z]?\.)", head)))

def surname2(ref):
    head = ref.split(' (')[0]
    m = re.findall(r"(?:, |& )([A-ZÀ-Ž][\w'’\-À-ž ]*?), (?:[A-Z][a-z]?\.)", head)
    return m[0] if m else ''

missing, fmt = [], []
for k, ref in REFS.items():
    sur, yr = k.split('|')
    ys = re.escape(yr)
    pat = re.escape(sur) + r"( et al\.| and [A-ZÀ-Ž][\w'’\-À-ž]+(?: [A-ZÀ-Ž][\w'’\-À-ž]+)?)?(?:, | \()" + ys + r"(?![0-9a-z])"
    hits = [m.group(1) for m in re.finditer(pat, ALL)]
    if not hits: missing.append(k); continue
    n = n_authors(ref)
    for h in set(hits):
        form = 'single' if not h else ('etal' if 'et al' in h else 'two')
        want = 'single' if n == 1 else ('two' if n == 2 else 'etal')
        if form != want: fmt.append((k, h or '(single)', n, ref[:80]))
print('cited keys:', len(REFS) - len(missing), '/', len(REFS))
if missing: print('NOT CITED:', missing)
for f in fmt: print('FORMAT?', f)

# ---- 2. every in-text citation resolves to a key
SURN = {k.split('|')[0] for k in REFS}
cand = re.finditer(r"([A-ZÀ-Ž][\w'’\-À-ž]+(?: [A-ZÀ-Ž][\w'’\-À-ž]+)?)( et al\.| and [A-ZÀ-Ž][\w'’\-À-ž]+(?: [A-ZÀ-Ž][\w'’\-À-ž]+)?)?(?:, | \()(\d{4}[ab]?|n\.d\.)(?![0-9])", ALL)
unres = set()
for m in cand:
    sur, yr = m.group(1), m.group(3)
    if sur not in SURN:
        last = sur.split()[-1]
        if last in SURN: sur = last
        else:
            if m.group(2): unres.add(m.group(0))
            continue
    if f'{sur}|{yr}' not in REFS: unres.add(m.group(0))
for u in sorted(unres): print('UNRESOLVED:', u)
if missing or unres or fmt:
    if '--force' not in sys.argv: sys.exit('citation check failed')

# ---- 3. reference list
def sortkey(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
from dsl import h1
h1('References', newpage=False)
for ref in sorted(REFS.values(), key=sortkey):
    assert not re.search(r'\*\*|~~|_\{|\^\{', ref), ref
    B.append(dict(t='ref', text=ref))

blocks, F, T = resolve()
json.dump(dict(blocks=blocks, figdir=os.path.join(HERE, 'fig'), out=os.path.abspath(OUT), author='Animesh Panda',
               doctitle='AI-driven multimodal sensing of white rust in Indian mustard from leaf to satellite: a review',
               header='Review: AI-based multimodal sensing of white rust in Indian mustard'),
          open(os.path.join(HERE, 'content.json'), 'w'), ensure_ascii=False)
words = len(re.findall(r'\w+', ALL))
print('figures', len(F), 'tables', len(T), 'references', len(REFS), 'words (text, tables, captions)', words)
