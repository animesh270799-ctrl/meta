"""Rename the step sheets of the workbook (L5.4 → 'Step 5.4', L7_Predictions → 'Step 7 Predictions', …) at XML level, so that
formulas, chart references, hyperlinks and defined names keep working; step codes in every text cell and chart title → 1 … 7.
Usage: python3 wb_rename.py IN.xlsx OUT.xlsx"""
import os
import re
import sys
import zipfile

from lxml import etree

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rerun'))
from renum import SHEET, ren   # noqa: E402

NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
      'c': 'http://schemas.openxmlformats.org/drawingml/2006/chart',
      'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'vt': 'http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes'}
OLD = sorted(SHEET, key=len, reverse=True)


def fix_refs(s):
    if not s:
        return s
    for old in OLD:
        new = SHEET[old]
        s = s.replace(f"'{old}'!", f"'{new}'!")
        s = re.sub(r"(?<![A-Za-z0-9_.'])" + re.escape(old) + r"!", f"'{new}'!", s)
    return s


def run(src, dst):
    zin = zipfile.ZipFile(src)
    zout = zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED)
    stats = dict(sheets=0, formulas=0, links=0, strings=0, chart_refs=0, chart_text=0)
    for item in zin.infolist():
        data = zin.read(item.filename)
        name = item.filename
        if name == 'xl/workbook.xml':
            x = etree.fromstring(data)
            for sh in x.iterfind('.//m:sheets/m:sheet', NS):
                if sh.get('name') in SHEET:
                    sh.set('name', SHEET[sh.get('name')]); stats['sheets'] += 1
            for dn in x.iterfind('.//m:definedNames/m:definedName', NS):
                dn.text = fix_refs(dn.text)
            data = etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)
        elif name == 'docProps/app.xml':
            x = etree.fromstring(data)
            for t in x.iterfind('.//vt:lpstr', NS):
                if t.text in SHEET:
                    t.text = SHEET[t.text]
            data = etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)
        elif re.match(r'xl/worksheets/sheet\d+\.xml$', name):
            x = etree.fromstring(data)
            for tag in ('m:f', 'm:formula', 'm:formula1', 'm:formula2'):
                for f in x.iterfind('.//' + tag, NS):
                    new = fix_refs(f.text)
                    if new != f.text:
                        f.text = new; stats['formulas'] += 1
                    if tag == 'm:f':
                        v = f.getnext()
                        if v is not None and v.tag == '{%s}v' % NS['m']:
                            v.getparent().remove(v)          # cached value dropped; recalculated afterwards
            for h in x.iterfind('.//m:hyperlink', NS):
                if h.get('location'):
                    new = fix_refs(h.get('location') if '!' in h.get('location') else h.get('location'))
                    if new != h.get('location'):
                        h.set('location', new); stats['links'] += 1
            for t in x.iterfind('.//m:is//m:t', NS):
                t.text = ren(t.text)
            data = etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)
        elif re.match(r'xl/worksheets/_rels/sheet\d+\.xml\.rels$', name):
            x = etree.fromstring(data)
            for rel in x:
                tg = rel.get('Target') or ''
                if tg.startswith('#'):
                    new = '#' + fix_refs(tg[1:])
                    if new != tg:
                        rel.set('Target', new); stats['links'] += 1
            data = etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)
        elif name == 'xl/sharedStrings.xml':
            x = etree.fromstring(data)
            for t in x.iterfind('.//m:t', NS):
                if t.text and 'L' in t.text:
                    new = ren(t.text)
                    if new != t.text:
                        t.text = new; stats['strings'] += 1
            data = etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)
        elif re.match(r'xl/charts/chart\d+\.xml$', name):
            x = etree.fromstring(data)
            for f in x.iterfind('.//c:f', NS):
                new = fix_refs(f.text)
                if new != f.text:
                    f.text = new; stats['chart_refs'] += 1
            for t in list(x.iterfind('.//a:t', NS)) + list(x.iterfind('.//c:v', NS)):
                if t.text and 'L' in t.text:
                    new = ren(t.text)
                    if new != t.text:
                        t.text = new; stats['chart_text'] += 1
            data = etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)
        zout.writestr(item, data)
    zout.close()
    return stats


if __name__ == '__main__':
    print(run(sys.argv[1], sys.argv[2]))
