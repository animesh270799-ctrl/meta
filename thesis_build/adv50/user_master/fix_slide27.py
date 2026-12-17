"""Correct slide 27 (Objective 1 – optimal wavelengths of the hyperspectral camera) in the user's master deck.
Corrections (3 Dec 2026): band-pair maps on UNSCALED reflectance (483 bands); R + FD z-scored only as SHAP–CARS candidates;
explicit candidate step; why z-score after the maps; MCCV inside CARS; OW 'about 10–15'; stability with its reference.
Writes <master>_v2.pptx (whole deck) and a one-slide file with only the corrected slide.
Usage: python3 fix_slide27.py"""
import os, re, shutil, subprocess, sys, zipfile
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v1.pptx')
V2 = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v2.pptx')
ONE = os.path.join(H, '..', '..', 'outputs', 'Slide27_optimal_wavelengths_corrected.pptx')
SK = '/root/.claude/skills/synced/9bf50f97-a337-4b6b-8c8b-ebd229b7e0d3_d565bc3b-4006-4195-b033-a8c25dfdc114/pptx/scripts'
E = 914400
GREEN, LGREEN, BLUE, LBLUE, GOLD, LGOLD, TXT = '2E7D32', 'E8F3E9', '1F4E79', 'E3EDF7', '8A6100', 'FFF4D9', '1A1A1A'
FONT = ('<a:latin typeface="Times New Roman" pitchFamily="34" charset="0"/><a:ea typeface="Times New Roman" pitchFamily="34" charset="-122"/>'
        '<a:cs typeface="Times New Roman" pitchFamily="34" charset="-120"/>')


def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def run(t, col, b=False, sz=1400):
    return '<a:r><a:rPr lang="en-US" sz="%d"%s dirty="0"><a:solidFill><a:srgbClr val="%s"/></a:solidFill>%s</a:rPr><a:t>%s</a:t></a:r>' % (sz, ' b="1"' if b else '', col, FONT, esc(t))


def para(runs, sz=1400, algn='ctr'):
    return '<a:p><a:pPr marL="0" indent="0" algn="%s"><a:buNone/></a:pPr>%s<a:endParaRPr lang="en-US" sz="%d" dirty="0"/></a:p>' % (algn, ''.join(runs), sz)


def rect(i, x, y, w, h, fill, line, adj):
    return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="Box %d"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val %d"/></a:avLst></a:prstGeom><a:solidFill><a:srgbClr val="%s"/></a:solidFill>'
            '<a:ln w="15875"><a:solidFill><a:srgbClr val="%s"/></a:solidFill><a:prstDash val="solid"/></a:ln></p:spPr></p:sp>') % (i, i, x, y, w, h, adj, fill, line)


def text(i, x, y, w, h, paras):
    return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="Text %d"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln/></p:spPr><p:txBody><a:bodyPr wrap="square" lIns="508" tIns="508" rIns="508" bIns="508" rtlCol="0" anchor="ctr"/>'
            '<a:lstStyle/>%s</p:txBody></p:sp>') % (i, i, x, y, w, h, ''.join(paras))


FUNNEL = [('483 reflectance bands', 'unscaled; NDSI and RSI R² maps with DI (training plots)'),
          ('Effective ranges', 'bands in pairs with R² > 0.5 in both maps (else top 5%)'),
          ('Candidates: R + FD bands', 'inside the effective ranges, z-scored (training-plot constants)'),
          ('SHAP top 40%', 'random forest, 500 trees; mean |SHAP| per band'),
          ('CARS', 'PLS weights; 50 iterations; lowest GroupKFold(3) RMSE'),
          ('OW, about 10–15 bands', 'frozen; used unchanged by the models')]
SIDE = [('Band-pair maps (unscaled R)', 'NDSI = (Rλ1 − Rλ2) / (Rλ1 + Rλ2); RSI = Rλ1 / Rλ2; R² with DI', BLUE, LBLUE),
        ('Why z-score only after the maps', 'a ratio of z-scores has no physical meaning; FD is ≈ 100× smaller than R and PLS is scale-sensitive', BLUE, LBLUE),
        ('SHAP before CARS', 'SHAP drops bands with no model contribution; MCCV sets the PLS components; CARS drops redundant bands', BLUE, LBLUE),
        ('Stability', 'repeat runs with different seeds; how often each band is chosen', GOLD, LGOLD)]
OUTPUT = 'about 10–15 optimal wavelengths (OW), reflectance or first-derivative bands, selected on the training plots only.'
REFS = 'Ma et al. (2026); Mandal et al. (2023); Tian et al. (2021); Demetriades-Shah et al. (1990); Lundberg and Lee (2017); Li et al. (2009); Meinshausen and Bühlmann (2010)'


def fix(xml):
    # drop the old funnel (ids 6–15) and side boxes (ids 16–21)
    xml = re.sub(r'<p:sp><p:nvSpPr><p:cNvPr id="(?:[6-9]|1\d|2[01])" name="[^"]*"/>.*?</p:sp>', '', xml, flags=re.S)
    new, nid = [], 40
    y0, step, h = 961054, int(0.78 * E), int(0.68 * E)
    for k, (t, b) in enumerate(FUNNEL):
        w = int((7.6 - 0.5 * k) * E); x = 411480 + (int(7.6 * E) - w) // 2; y = y0 + k * step
        col, fill = (GOLD, LGOLD) if k == len(FUNNEL) - 1 else (GREEN, LGREEN)
        new.append(rect(nid, x, y, w, h, fill, col, 6098)); new.append(text(nid + 1, x, y, w, h, [para([run(t, col, True)]), para([run(b, TXT)])])); nid += 2
    sx, sw, sh, sg = 7680960, 4096512, int(1.06 * E), int(0.153 * E)
    for k, (t, b, col, fill) in enumerate(SIDE):
        y = y0 + k * (sh + sg)
        new.append(rect(nid, sx, y, sw, sh, fill, col, 4000)); new.append(text(nid + 1, sx + 36576, y + 18288, sw - 73152, sh - 36576, [para([run(t, col, True)]), para([run(b, TXT)])])); nid += 2
    xml = xml.replace('</p:spTree>', ''.join(new) + '</p:spTree>')
    xml = xml.replace('<a:t>10-15 optimal wavelengths (OW) selected on the training plots.</a:t>', '<a:t>%s</a:t>' % esc(OUTPUT))
    xml = xml.replace('<a:t>Ma et al. (2026); Tian et al. (2021); Mandal et al. (2023)</a:t>', '<a:t>%s</a:t>' % esc(REFS))
    xml = xml.replace('<a:off x="365760" y="5971594"/><a:ext cx="11457432" cy="329184"/>', '<a:off x="365760" y="5971594"/><a:ext cx="11457432" cy="438912"/>')  # room for two lines
    assert OUTPUT.split()[1] in xml and 'Meinshausen' in xml, 'output/reference text not replaced'
    ids = re.findall(r'<p:cNvPr id="(\d+)"', xml); assert len(ids) == len(set(ids)), 'duplicate shape ids'
    return xml


def unpack(src, d):
    if os.path.isdir(d): shutil.rmtree(d)
    zipfile.ZipFile(src).extractall(d)


def pack(d, out):
    if os.path.exists(out): os.remove(out)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(d):
            for f in files:
                p = os.path.join(root, f); a = os.path.relpath(p, d)
                z.write(p, a, compress_type=zipfile.ZIP_STORED if a == 'mimetype' else zipfile.ZIP_DEFLATED)


TMP = os.path.join(os.environ.get('SCRATCH', '/tmp'), 'fix27')
# 1 whole deck v2
unpack(SRC, TMP)
f = os.path.join(TMP, 'ppt', 'slides', 'slide27.xml')
x = open(f, encoding='utf8').read(); assert 'optimal wavelengths of the hyperspectral camera' in x
open(f, 'w', encoding='utf8').write(fix(x))
pack(TMP, V2)
# 2 one-slide file: keep only slide 27 in the slide list and sections, then remove orphans
rels = open(os.path.join(TMP, 'ppt', '_rels', 'presentation.xml.rels'), encoding='utf8').read()
rid = re.search(r'Id="(rId\d+)"[^>]*Target="slides/slide27.xml"|Target="slides/slide27.xml"[^>]*Id="(rId\d+)"', rels); rid = rid.group(1) or rid.group(2)
pf = os.path.join(TMP, 'ppt', 'presentation.xml'); p = open(pf, encoding='utf8').read()
keep = re.search(r'<p:sldId id="(\d+)" r:id="%s"/>' % rid, p).group(0); sid = re.search(r'id="(\d+)"', keep).group(1)
p = re.sub(r'<p:sldIdLst>.*?</p:sldIdLst>', '<p:sldIdLst>%s</p:sldIdLst>' % keep, p, flags=re.S)
p = re.sub(r'<p14:sldId id="(\d+)"/>', lambda m: m.group(0) if m.group(1) == sid else '', p)
p = re.sub(r'<p14:section name="[^"]*" id="[^"]*"><p14:sldIdLst/></p14:section>', '', p)
open(pf, 'w', encoding='utf8').write(p)
subprocess.run([sys.executable, os.path.join(SK, 'clean.py'), TMP], check=True, stdout=subprocess.DEVNULL)
pack(TMP, ONE)
print('written', V2, 'and', os.path.abspath(ONE))
