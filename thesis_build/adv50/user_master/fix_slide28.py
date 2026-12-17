"""Correct slide 28 (Objective 1 – indices, White Rust Index and redundancy filter) of the user's master deck.
Corrections (3 Dec 2026), aligned with the v3 methodology (Steps 1.3.2, 1.4.1, 1.4.2):
WRI search on unscaled reflectance of the training plots, bands at 6-nm steps inside the effective ranges (not 'λ3 all bands'),
w ∈ {−1, −0.5, 0, 0.5, 1}, kept by |r| with DI and its balanced accuracy reported; candidates 'best NDSI, best RSI';
ranking on training plots with all dates pooled; greedy filter written step by step; ReliefF (Tasks A, B) / RReliefF (Task C), k = 10;
two new reason boxes (why filter before ReliefF; unscaled or z-scored); Ma et al. (2026) added (Relief top five);
references moved to the bottom as on the user's slide.
Reads the v2 master (made by fix_slide27.py) and writes the v3 master + a one-slide file.
Usage: SCRATCH=<dir> python3 fix_slide28.py"""
import os, re, shutil, subprocess, sys, zipfile
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v2.pptx')
OUT = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v3.pptx')
ONE = os.path.join(H, '..', '..', 'outputs', 'Slide28_indices_WRI_filter_corrected.pptx')
SK = '/root/.claude/skills/synced/9bf50f97-a337-4b6b-8c8b-ebd229b7e0d3_d565bc3b-4006-4195-b033-a8c25dfdc114/pptx/scripts'
SLIDE = 'slide28.xml'
E = 914400
GREEN, LGREEN, BLUE, LBLUE, GOLD, LGOLD, RED, LRED, PURPLE = '2E7D32', 'E8F3E9', '1F4E79', 'E3EDF7', '8A6100', 'FFF4D9', 'B03A2E', 'F9E7E7', '5B2C83'
TXT, GREY, NAVY = '1A1A1A', '404040', '1F3864'
FONT = ('<a:latin typeface="Times New Roman" pitchFamily="34" charset="0"/><a:ea typeface="Times New Roman" pitchFamily="34" charset="-122"/>'
        '<a:cs typeface="Times New Roman" pitchFamily="34" charset="-120"/>')


def emu(v): return int(round(v * E))
def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def run(t, col, b=False, sz=1400, i=False):
    return '<a:r><a:rPr lang="en-US" sz="%d"%s%s dirty="0"><a:solidFill><a:srgbClr val="%s"/></a:solidFill>%s</a:rPr><a:t>%s</a:t></a:r>' % (
        sz, ' b="1"' if b else '', ' i="1"' if i else '', col, FONT, esc(t))


def para(runs, sz=1400, algn='ctr'):
    return '<a:p><a:pPr marL="0" indent="0" algn="%s"><a:buNone/></a:pPr>%s<a:endParaRPr lang="en-US" sz="%d" dirty="0"/></a:p>' % (algn, ''.join(runs), sz)


def rect(i, x, y, w, h, fill, line, adj, lw=15875):
    return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="Box %d"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val %d"/></a:avLst></a:prstGeom><a:solidFill><a:srgbClr val="%s"/></a:solidFill>'
            '<a:ln w="%d"><a:solidFill><a:srgbClr val="%s"/></a:solidFill><a:prstDash val="solid"/></a:ln></p:spPr></p:sp>') % (i, i, x, y, w, h, adj, fill, lw, line)


def text(i, x, y, w, h, paras, anchor='ctr', ins=508):
    return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="Text %d"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln/></p:spPr><p:txBody><a:bodyPr wrap="square" lIns="%d" tIns="%d" rIns="%d" bIns="%d" rtlCol="0" anchor="%s"/>'
            '<a:lstStyle/>%s</p:txBody></p:sp>') % (i, i, x, y, w, h, ins, ins, ins, ins, anchor, ''.join(paras))


def arrow(i, x, y, w):
    return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="Arrow %d"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="0"/></a:xfrm>'
            '<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:noFill/><a:ln w="19050"><a:solidFill><a:srgbClr val="595959"/></a:solidFill><a:prstDash val="solid"/>'
            '<a:tailEnd type="triangle"/></a:ln></p:spPr></p:sp>') % (i, i, x, y, w)


# ---------------- content
FORMULA = [('WRI', GREEN, 1.15), ('=', None, 0.40), ('NDSI(λ1, λ2)', BLUE, 2.05), ('+', None, 0.40), ('w', GOLD, 0.65), ('×', None, 0.40), ('Rλ3', PURPLE, 1.00)]
SEARCH = ('Training plots, unscaled reflectance: bands at 6-nm steps inside the effective ranges; λ1, λ2 ≥ 50 nm apart; '
          'w ∈ {−1, −0.5, 0, 0.5, 1}; keep the highest |r| with DI and report its balanced accuracy (healthy vs diseased); '
          'form of Mahlein et al. (2013)')
FLOW = [('66 candidates', '48 published + 3 red edge + 12 continuum removal + best NDSI, best RSI and WRI; all from unscaled reflectance', GREEN, LGREEN),
        ('Rank by relevance', '|r| with DI (Tasks B, C); JM distance, healthy vs diseased (Task\u00a0A); training plots, all dates pooled', BLUE, LBLUE),
        ('Greedy filter', 'keep the top-ranked index; remove every index with Pearson or Spearman |r| > 0.9 to it; repeat with the rest', RED, LRED),
        ('ReliefF / RReliefF', 'ReliefF for classes (Tasks A, B), RReliefF for DI (Task C); k = 10 neighbours; top 5 per task = VI', GREEN, LGREEN)]
WHY = [('Why |r| > 0.9', 'no universal limit; above 0.9 = strong redundancy (Nitu et al., 2025); rice sheath blight: features with r > 0.9 to a better-ranked one removed (Lin\u00a0et\u00a0al., 2024)', GOLD, LGOLD),
       ('Why filter before ReliefF', 'ReliefF does not remove near-copies: the Relief top five of Ma et al. (2026) included PSSRb and SR, which their own correlation analysis showed were strongly correlated', BLUE, LBLUE),
       ('Unscaled or z-scored?', 'indices are made from unscaled reflectance; |r|, JM distance and ReliefF (it divides by each feature’s range) give the same result on z-scores', BLUE, LBLUE)]
OUTPUT = ('five non-redundant indices (VI) per task, from the training plots only; the WRI stays only if it passes the filter and ReliefF; '
          'VI then join OW and texture at the VIF step.')
REFS = 'Mahlein et al. (2013); Ma et al. (2026); Lin et al. (2024); Nitu et al. (2025); Robnik-Šikonja and Kononenko (2003)'


def fix(xml):
    # keep the title (id 2) and the slide number (id 31); rebuild everything else
    xml = re.sub(r'<p:sp><p:nvSpPr><p:cNvPr id="(?:[3-9]|[12]\d|30)" name="[^"]*"/>.*?</p:sp>', '', xml, flags=re.S)
    new, nid = [], 40
    # row 1: WRI formula + search rule
    x, y, h = 0.45, 1.08, 0.70
    for t, col, w in FORMULA:
        if col:
            new.append(rect(nid, emu(x), emu(y), emu(w), emu(h), col, col, 7143, 12700))
            new.append(text(nid + 1, emu(x), emu(y), emu(w), emu(h), [para([run(t, 'FFFFFF', True, 2000)], 2000)], ins=381)); nid += 2
        else:
            new.append(text(nid, emu(x), emu(y), emu(w), emu(h), [para([run(t, GREY, False, 2400)], 2400)], ins=381)); nid += 1
        x += w
    new.append(text(nid, emu(6.70), emu(0.99), emu(12.88 - 6.70), emu(0.88), [para([run(SEARCH, TXT, False, 1300, True)], 1300, 'l')])); nid += 1
    # row 2: four-step flow with arrows (same x and widths as the user's slide)
    bx, bw, by, bh = [411480, 3316986, 6222492, 9127998], 2649474, emu(2.08), emu(1.78)
    for k, (t, b, col, fill) in enumerate(FLOW):
        new.append(rect(nid, bx[k], by, bw, bh, fill, col, 3429))
        new.append(text(nid + 1, bx[k] + 36576, by + 18288, bw - 73152, bh - 36576, [para([run(t, col, True)]), para([run(b, TXT)])])); nid += 2
        if k < 3:
            new.append(arrow(nid, bx[k] + bw + 18288, by + bh // 2, bx[k + 1] - bx[k] - bw - 36576)); nid += 1
    # row 3: three reason boxes
    W3, G3, y3, h3 = (11365992 - 2 * 182880) // 3, 182880, emu(4.10), emu(1.48)
    for k, (t, b, col, fill) in enumerate(WHY):
        x3 = 411480 + k * (W3 + G3)
        new.append(rect(nid, x3, y3, W3, h3, fill, col, 4615))
        new.append(text(nid + 1, x3 + 36576, y3 + 18288, W3 - 73152, h3 - 36576, [para([run(t, col, True)]), para([run(b, TXT)])])); nid += 2
    # output and references (references at the bottom, as on the user's slide)
    new.append(rect(nid, 365760, emu(5.75), 11457432, emu(0.62), 'E2EFDA', GREEN, 10909, 9525))
    new.append(text(nid + 1, 502920, emu(5.75), 11201400, emu(0.62), [para([run('Output: ', GREEN, True), run(OUTPUT, TXT)], 1400, 'l')])); nid += 2
    new.append(text(nid, 365760, 5971594, 11457432, 438912, [para([run('References: ', NAVY, True, 1200), run(REFS, GREY, False, 1200)], 1200, 'l')])); nid += 1
    xml = xml.replace('</p:spTree>', ''.join(new) + '</p:spTree>')
    assert 'Robnik' in xml and 'Greedy filter' in xml and 'indices, White Rust Index' in xml
    ids = re.findall(r'<p:cNvPr id="(\d+)"', xml); assert len(ids) == len(set(ids)), 'duplicate shape ids'
    return xml


def pack(d, out):
    if os.path.exists(out): os.remove(out)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(d):
            for f in files:
                p = os.path.join(root, f); z.write(p, os.path.relpath(p, d))


TMP = os.path.join(os.environ.get('SCRATCH', '/tmp'), 'fix28')
if os.path.isdir(TMP): shutil.rmtree(TMP)
zipfile.ZipFile(SRC).extractall(TMP)
f = os.path.join(TMP, 'ppt', 'slides', SLIDE)
x = open(f, encoding='utf8').read(); assert 'indices, White Rust Index and redundancy filter' in x
open(f, 'w', encoding='utf8').write(fix(x))
pack(TMP, OUT)
# one-slide file: keep only this slide in the slide list and the sections, then remove orphans
rels = open(os.path.join(TMP, 'ppt', '_rels', 'presentation.xml.rels'), encoding='utf8').read()
m = re.search(r'Id="(rId\d+)"[^>]*Target="slides/%s"|Target="slides/%s"[^>]*Id="(rId\d+)"' % (SLIDE, SLIDE), rels); rid = m.group(1) or m.group(2)
pf = os.path.join(TMP, 'ppt', 'presentation.xml'); p = open(pf, encoding='utf8').read()
keep = re.search(r'<p:sldId id="(\d+)" r:id="%s"/>' % rid, p).group(0); sid = re.search(r'id="(\d+)"', keep).group(1)
p = re.sub(r'<p:sldIdLst>.*?</p:sldIdLst>', '<p:sldIdLst>%s</p:sldIdLst>' % keep, p, flags=re.S)
p = re.sub(r'<p14:sldId id="(\d+)"/>', lambda mm: mm.group(0) if mm.group(1) == sid else '', p)
p = re.sub(r'<p14:section name="[^"]*" id="[^"]*"><p14:sldIdLst/></p14:section>', '', p)
open(pf, 'w', encoding='utf8').write(p)
subprocess.run([sys.executable, os.path.join(SK, 'clean.py'), TMP], check=True, stdout=subprocess.DEVNULL)
pack(TMP, ONE)
print('written', OUT, 'and', os.path.abspath(ONE))
