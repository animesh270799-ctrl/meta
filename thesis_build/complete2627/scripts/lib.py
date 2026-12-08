import re

EMU = 914400


def rd(p):
    return open(p, encoding='utf-8').read()


def wr(p, s):
    open(p, 'w', encoding='utf-8').write(s)


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def rep1(x, old, new):
    c = x.count(old)
    assert c == 1, ('count', c, old[:120])
    return x.replace(old, new)


def find_t(x, text):
    k = '<a:t>' + esc(text) + '</a:t>'
    i = x.find(k)
    if i < 0:
        k = '<a:t>' + text + '</a:t>'
        i = x.find(k)
    assert i >= 0, ('missing', text[:100])
    assert x.count(k) == 1, ('dup', text[:100])
    return i, k


def rpr_of(x, text):
    i, k = find_t(x, text)
    s = x.rfind('<a:r>', 0, i)
    seg = x[s:i]
    m = re.search(r'<a:rPr[^>]*/>|<a:rPr[^>]*(?<!/)>.*?</a:rPr>', seg, re.S)
    return m.group(0) if m else ''


def ref_rpr(x):
    for m in re.finditer(r'<a:rPr(?=[^>]*\bi="1")[^>]*(?<!/)>.*?</a:rPr>', x, re.S):
        if '2F5D8A' in m.group(0):
            return m.group(0)
    raise AssertionError('no ref run')


def run(rpr, t):
    return '<a:r>' + rpr + '<a:t>' + esc(t) + '</a:t></a:r>'


def set_t(x, old, new):
    i, k = find_t(x, old)
    return x[:i] + '<a:t>' + esc(new) + '</a:t>' + x[i + len(k):]


def after_run(x, text, xml):
    i, k = find_t(x, text)
    e = x.find('</a:r>', i) + 6
    return x[:e] + xml + x[e:]


def para_of(x, text):
    i, k = find_t(x, text)
    s = x.rfind('<a:p>', 0, i)
    e = x.find('</a:p>', i) + 6
    return s, e


def ppr_of(x, text):
    s, e = para_of(x, text)
    seg = x[s:e]
    m = re.match(r'<a:p>(<a:pPr[^>]*/>|<a:pPr[^>]*(?<!/)>.*?</a:pPr>)', seg, re.S)
    return m.group(1) if m else ''


def add_para_after(x, text, runs_xml, ppr=None):
    s, e = para_of(x, text)
    if ppr is None:
        ppr = ppr_of(x, text)
    return x[:e] + '<a:p>' + ppr + runs_xml + '</a:p>' + x[e:]


def shape_span(x, name):
    k = 'name="' + name + '"'
    assert x.count(k) == 1, ('shape', name, x.count(k))
    i = x.find(k)
    s = max(x.rfind('<p:sp>', 0, i), x.rfind('<p:cxnSp>', 0, i))
    tag = '</p:cxnSp>' if x[s:s + 9] == '<p:cxnSp>' else '</p:sp>'
    e = x.find(tag, i) + len(tag)
    return s, e


def geom(x, name, y=None, cy=None, dy=None, dcy=None):
    s, e = shape_span(x, name)
    seg = x[s:e]
    m = re.search(r'<a:off x="(\d+)" y="(\d+)"/><a:ext cx="(\d+)" cy="(\d+)"/>', seg)
    ox, oy, cx, ocy = map(int, m.groups())
    ny = oy if y is None else int(y * EMU)
    nc = ocy if cy is None else int(cy * EMU)
    if dy is not None:
        ny = oy + int(dy * EMU)
    if dcy is not None:
        nc = ocy + int(dcy * EMU)
    seg = seg.replace(m.group(0), f'<a:off x="{ox}" y="{ny}"/><a:ext cx="{cx}" cy="{nc}"/>')
    return x[:s] + seg + x[e:]


def clone_shape(x, name, new_id, new_name, y, cy, paras_xml):
    """copy a text shape, give it a new id/name/position and replace its paragraphs"""
    s, e = shape_span(x, name)
    seg = x[s:e]
    seg = re.sub(r'<p:cNvPr id="\d+" name="[^"]*"', f'<p:cNvPr id="{new_id}" name="{new_name}"', seg, count=1)
    m = re.search(r'<a:off x="(\d+)" y="(\d+)"/><a:ext cx="(\d+)" cy="(\d+)"/>', seg)
    seg = seg.replace(m.group(0), f'<a:off x="{m.group(1)}" y="{int(y * EMU)}"/><a:ext cx="{m.group(3)}" cy="{int(cy * EMU)}"/>')
    a = seg.find('<a:p>')
    b = seg.rfind('</a:p>') + 6
    seg = seg[:a] + paras_xml + seg[b:]
    i = x.rfind('</p:spTree>')
    return x[:i] + seg + x[i:]


# ---------- notes helpers (paragraphs are <a:p><a:r><a:t>..</a:t></a:r></a:p>) ----------

def npara(t):
    return '<a:p><a:r><a:t>' + esc(t) + '</a:t></a:r></a:p>'


def n_paras(x):
    return [(m.start(), m.end(), ''.join(re.findall(r'<a:t>([^<]*)</a:t>', m.group(0))))
            for m in re.finditer(r'<a:p>.*?</a:p>', x, re.S)]


def n_find(x, start):
    hits = [p for p in n_paras(x) if p[2].startswith(esc(start)) or p[2].startswith(start)]
    assert len(hits) == 1, ('notes para', start[:80], len(hits))
    return hits[0]


def n_set(x, start, new_text):
    s, e, t = n_find(x, start)
    return x[:s] + npara(new_text) + x[e:]


def n_sub(x, start, old, new):
    s, e, t = n_find(x, start)
    seg = x[s:e]
    seg = rep1(seg, esc(old), esc(new)) if esc(old) in seg else rep1(seg, old, esc(new))
    return x[:s] + seg + x[e:]


def n_after(x, start, lines):
    s, e, t = n_find(x, start)
    return x[:e] + ''.join(npara(l) for l in lines) + x[e:]


def n_before(x, start, lines):
    s, e, t = n_find(x, start)
    return x[:s] + ''.join(npara(l) for l in lines) + x[s:]


def n_add_studies(x, bullets):
    """append bullets at the end of the STUDIES FOLLOWED section (before the blank line before REFERENCES)"""
    ps = n_paras(x)
    idx = [i for i, p in enumerate(ps) if p[2].startswith('STUDIES FOLLOWED')]
    assert idx, 'no studies section'
    j = idx[0] + 1
    last = idx[0]
    while j < len(ps) and ps[j][2].startswith('•'):
        last = j
        j += 1
    e = ps[last][1]
    return x[:e] + ''.join(npara(b) for b in bullets) + x[e:]


def n_add_refs(x, refs):
    ps = n_paras(x)
    idx = [i for i, p in enumerate(ps) if p[2].startswith('REFERENCES (full')]
    assert idx, 'no refs'
    for r in refs:
        ps = n_paras(x)
        h = [i for i, p in enumerate(ps) if p[2].startswith('REFERENCES (full')][0]
        existing = ps[h + 1:]
        key = r[:30]
        if any(esc(key) in p[2] or key in p[2] for p in existing):
            continue
        pos = None
        for p in existing:
            if p[2] and p[2].lower() > esc(r).lower():
                pos = p[0]
                break
        if pos is None:
            pos = existing[-1][1] if existing else ps[h][1]
        x = x[:pos] + npara(r) + x[pos:]
    return x


def n_replace_ref(x, start, new):
    return n_set(x, start, new)
