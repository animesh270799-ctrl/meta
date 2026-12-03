"""Shared helpers for correcting single slides of the user's master deck (Times New Roman, the deck's colours).
build(src, out, one, slide, must_contain, fix) rewrites ppt/slides/<slide> with fix(xml), writes the whole deck to `out`
and a one-slide file (only that slide) to `one`."""
import os, re, shutil, subprocess, sys, zipfile
E = 914400
SK = '/root/.claude/skills/synced/9bf50f97-a337-4b6b-8c8b-ebd229b7e0d3_d565bc3b-4006-4195-b033-a8c25dfdc114/pptx/scripts'
GREEN, LGREEN, BLUE, LBLUE, GOLD, LGOLD, RED, LRED = '2E7D32', 'E8F3E9', '1F4E79', 'E3EDF7', '8A6100', 'FFF4D9', 'B03A2E', 'F9E7E7'
GREYC, LGREY, PURPLE, TXT, GREY, NAVY = '595959', 'F2F2F2', '5B2C83', '1A1A1A', '404040', '1F3864'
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


def box(nid, x, y, w, h, title, body, col, fill, adj=3429):
    """rounded box with a bold coloured title line and a body line; returns (xml, next id)"""
    xml = rect(nid, x, y, w, h, fill, col, adj) + text(nid + 1, x + 36576, y + 18288, w - 73152, h - 36576, [para([run(title, col, True)]), para([run(body, TXT)])])
    return xml, nid + 2


def output_and_refs(nid, out_text, refs, y_out=5.75, h_out=0.62):
    xml = rect(nid, 365760, emu(y_out), 11457432, emu(h_out), 'E2EFDA', GREEN, 10909, 9525)
    xml += text(nid + 1, 502920, emu(y_out), 11201400, emu(h_out), [para([run('Output: ', GREEN, True), run(out_text, TXT)], 1400, 'l')])
    xml += text(nid + 2, 365760, 5971594, 11457432, 438912, [para([run('References: ', NAVY, True, 1200), run(refs, GREY, False, 1200)], 1200, 'l')])
    return xml, nid + 3


def strip_shapes(xml, keep=('2',)):
    """remove every <p:sp> except the kept ids and the slide-number placeholder"""
    def repl(m):
        s = m.group(0); i = re.search(r'<p:cNvPr id="(\d+)" name="([^"]*)"', s)
        return s if (i.group(1) in keep or 'Slide Number' in i.group(2)) else ''
    return re.sub(r'<p:sp>.*?</p:sp>', repl, xml, flags=re.S)


def finish(xml, new):
    xml = xml.replace('</p:spTree>', ''.join(new) + '</p:spTree>')
    ids = re.findall(r'<p:cNvPr id="(\d+)"', xml); assert len(ids) == len(set(ids)), 'duplicate shape ids'
    return xml


def _pack(d, out):
    if os.path.exists(out): os.remove(out)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(d):
            for f in files:
                p = os.path.join(root, f); z.write(p, os.path.relpath(p, d))


def build(src, out, one, slide, must_contain, fix, tmp):
    if os.path.isdir(tmp): shutil.rmtree(tmp)
    zipfile.ZipFile(src).extractall(tmp)
    f = os.path.join(tmp, 'ppt', 'slides', slide)
    x = open(f, encoding='utf8').read(); assert must_contain in x, 'wrong slide: ' + slide
    open(f, 'w', encoding='utf8').write(fix(x))
    _pack(tmp, out)
    rels = open(os.path.join(tmp, 'ppt', '_rels', 'presentation.xml.rels'), encoding='utf8').read()
    m = re.search(r'Id="(rId\d+)"[^>]*Target="slides/%s"|Target="slides/%s"[^>]*Id="(rId\d+)"' % (slide, slide), rels); rid = m.group(1) or m.group(2)
    pf = os.path.join(tmp, 'ppt', 'presentation.xml'); p = open(pf, encoding='utf8').read()
    keep = re.search(r'<p:sldId id="(\d+)" r:id="%s"/>' % rid, p).group(0); sid = re.search(r'id="(\d+)"', keep).group(1)
    p = re.sub(r'<p:sldIdLst>.*?</p:sldIdLst>', '<p:sldIdLst>%s</p:sldIdLst>' % keep, p, flags=re.S)
    p = re.sub(r'<p14:sldId id="(\d+)"/>', lambda mm: mm.group(0) if mm.group(1) == sid else '', p)
    p = re.sub(r'<p14:section name="[^"]*" id="[^"]*"><p14:sldIdLst/></p14:section>', '', p)
    open(pf, 'w', encoding='utf8').write(p)
    subprocess.run([sys.executable, os.path.join(SK, 'clean.py'), tmp], check=True, stdout=subprocess.DEVNULL)
    _pack(tmp, one)
    print('written', out, 'and', os.path.abspath(one))
